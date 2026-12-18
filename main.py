import time
import cv2
from core.camera import Camera
from core.hand_tracker import HandTracker
from core.gesture import classify
from core.sequence import SequenceTracker
from core.features import extract
from core.enrollment import Enrollment
from core.verifier import verify
from core.score_log import log_attempt
from core.liveness import Challenge, micro_movement, log_liveness
from core.decision import decide
from core.trace_log import save_trace
from core.duress import route
from security.template_store import open_store
from security.event_log import EventLog
from vault.real_vault import RealVault
from vault.decoy_vault import DecoyVault
from ui.overlay import draw_hud, draw_vault
import config

TEST_LABELS = {ord("1"): "genuine", ord("2"): "friend", ord("3"): "imitation",
               ord("4"): "replay_pure", ord("5"): "replay_live"}
TEAL, RED, GOLD, WHITE, GREY = ((212, 234, 94), (133, 113, 251), (76, 200, 245),
                                (255, 255, 255), (150, 150, 150))


def put(frame, text, pos, colour=WHITE, scale=0.6, thick=1):
    cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, colour, thick)


def main():
    store, profile = open_store()          # unlock first, before the camera starts

    tester = input("Tester name for this run (blank = you): ").strip() or "owner"

    cam = Camera()
    tracker = HandTracker()
    seq = SequenceTracker()
    prev_state = seq.state
    events = EventLog(store.passphrase)
    real_vault = RealVault(store.passphrase)
    decoy_vault = DecoyVault()
    events.record("SYSTEM_START")

    label = "login" if profile else None     # "login", a test label, or None
    enrolling, challenge, pending, vault_view = None, None, None, None
    banner = ("", GOLD, 0.0)                 # text, colour, shown-until time
    is_test = lambda: label not in (None, "login")

    print("Click the SIGIL window. Keys: e enroll | a add session | "
          "1-5 test modes | 0 back to login | q quit")

    while True:
        frame = cam.read()
        if frame is None:
            break

        landmarks = tracker.process(frame)
        tracker.draw(frame)
        gesture = classify(landmarks)

        if challenge:
            challenge.update(gesture)
            if challenge.state != Challenge.PENDING:
                live_ok = challenge.state == Challenge.PASSED
                jitter = pending["jitter"]
                granted, why = decide(True, live_ok, jitter >= config.JITTER_MIN)
                if pending["test"]:
                    log_liveness(pending["label"], live_ok, challenge, jitter)
                mode = route(challenge, granted)

                word = "ACCESS GRANTED" if granted else "ACCESS DENIED"
                banner = (f"{word} ({why})", TEAL if granted else RED, time.time() + 4)
                print(f"[{pending['label']}] behavior {pending['score']:.2f} OK | "
                      f"challenge {challenge.target}: {challenge.state} "
                      f"{challenge.reason} -> {word}")

                if mode == "denied":
                    events.record("LOGIN_DENIED", f"{pending['label']}: {why}")
                elif mode == "decoy":
                    events.record("DURESS_ACTIVATED", pending["label"])
                    vault_view = ("VAULT", decoy_vault.items(),
                                  time.time() + config.VAULT_SHOW_SECONDS)
                else:
                    events.record("LOGIN_GRANTED", pending["label"])
                    vault_view = ("VAULT", real_vault.items(),
                                  time.time() + config.VAULT_SHOW_SECONDS)
                challenge, pending = None, None
            draw_hud(frame, gesture, seq)
        else:
            state = seq.update(gesture, landmarks)
            finished = (state in (seq.SUCCESS, seq.FAILED)
                        and prev_state not in (seq.SUCCESS, seq.FAILED))
            if finished:
                result = seq.last_result
                features = extract(result) if result["success"] else None

                if enrolling:
                    if features:
                        enrolling.add(features)
                        print(f"Enrollment sample {enrolling.new}/{enrolling.target}")
                        if enrolling.done:
                            profile = enrolling.build_profile()
                            store.save(profile)
                            events.record("ENROLLED", f"{profile['samples']} samples")
                            print("Profile saved (encrypted). Back to login mode.")
                            enrolling, label = None, "login"
                    else:
                        print("Sample rejected. Keep your hand in view and try again.")

                elif label and profile:
                    if features:
                        ok, s, z = verify(features, profile)
                        if is_test():
                            log_attempt(label, s, ok, z, features)
                            save_trace(label, tester, result, features)
                        if ok:
                            challenge = Challenge(config.SEQUENCE[-1])
                            pending = {"label": label, "score": s, "test": is_test(),
                                       "jitter": micro_movement(result["trace"])}
                        else:
                            banner = (f"ACCESS DENIED (behavior {s:.2f})", RED,
                                      time.time() + 4)
                            print(f"[{label}] behavior {s:.2f} -> DENIED")
                            events.record("LOGIN_DENIED", f"{label}: behavior {s:.2f}")
                    else:
                        banner = ("ACCESS DENIED (sequence failed)", RED, time.time() + 4)
                        print(f"[{label}] sequence failed -> DENIED")
                        events.record("LOGIN_DENIED", f"{label}: sequence failed")
            prev_state = state
            draw_hud(frame, gesture, seq)

        # ---------- status and hints ----------
        h = frame.shape[0]
        if enrolling:
            put(frame, f"ENROLLING  {enrolling.new}/{enrolling.target}",
                (20, 140), TEAL, 0.7, 2)
            hint = "Perform the sequence naturally, at your normal pace"
        elif challenge:
            put(frame, "LOCKED - challenge", (20, 140), GOLD, 0.7, 2)
            put(frame, f"Show {challenge.target} now!", (20, 175), GOLD, 0.9, 2)
            hint = "Answer within 5 seconds"
        elif profile is None:
            put(frame, "NO PROFILE", (20, 140), RED, 0.7, 2)
            hint = "Press e to enroll (10 samples)"
        else:
            put(frame, f"{'TEST: ' + label.upper() if is_test() else 'LOCKED'}",
                (20, 140), GOLD if is_test() else WHITE, 0.7, 2)
            hint = "Perform your sequence to unlock"
            if time.time() < banner[2]:
                put(frame, banner[0], (20, 175), banner[1], 0.7, 2)

        put(frame, hint, (20, h - 55), WHITE, 0.55)
        put(frame, "e enroll | a add session | 1-5 test | 0 login | q quit",
            (20, h - 30), GREY, 0.45)

        if vault_view:
            if time.time() < vault_view[2]:
                draw_vault(frame, vault_view[0], vault_view[1])
            else:
                vault_view = None

        cv2.imshow("SIGIL", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("e"):
            enrolling, label, challenge, vault_view = Enrollment(), None, None, None
            print("\nEnrollment started.")
        if key == ord("a"):
            if profile is None or "raw" not in profile:
                print("Press e first to create a profile.")
            else:
                enrolling = Enrollment(profile["raw"], 10)
                label, challenge, vault_view = None, None, None
                print("\nAdding a new session (10 samples).")
        if key in TEST_LABELS and profile and not enrolling:
            label, challenge, vault_view = TEST_LABELS[key], None, None
            print(f"\nTest mode: {label}")
        if key == ord("0") and profile and not enrolling:
            label, challenge = "login", None
            print("\nLogin mode.")

    events.record("SYSTEM_STOP")
    cam.release()
    tracker.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()