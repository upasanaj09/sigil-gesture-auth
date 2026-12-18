import cv2
import numpy as np
import config

GOLD = (76, 200, 245)     # BGR
TEAL = (212, 234, 94)
RED = (133, 113, 251)
GREY = (190, 190, 190)
WHITE = (255, 255, 255)
AA=cv2.LINE_AA

def scrim(frame, top=130, bottom=150, strength=0.6):   # NEW
    """Darken the top and bottom edges so text is readable on any background."""
    h = frame.shape[0]
    t = np.linspace(1 - strength, 1, top, dtype=np.float32)[:, None, None]
    b = np.linspace(1, 1 - strength, bottom, dtype=np.float32)[:, None, None]
    frame[:top] = (frame[:top] * t).astype(np.uint8)
    frame[h - bottom:] = (frame[h - bottom:] * b).astype(np.uint8)


def draw_hud(frame, gesture, seq):
    h, w = frame.shape[:2]

    scrim(frame)

    # Step slots across the top
    for i, name in enumerate(config.SEQUENCE):
        x, y = 20 + i * 135, 20
        done = i < len(seq.steps)
        current = i == seq.index and seq.state in (seq.WAITING, seq.IN_PROGRESS)

        if done:
            cv2.rectangle(frame, (x, y), (x + 125, y + 40), TEAL, -1)
            colour = (20, 20, 20)
        else:
            cv2.rectangle(frame, (x, y), (x + 125, y + 40), GOLD if current else GREY, 2)
            colour = GOLD if current else GREY
        cv2.putText(frame, name, (x + 10, y + 27),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2, AA)

    # Live gesture
    cv2.putText(frame, f"Seen: {gesture}", (20, 88),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, WHITE, 1)

    # Hold progress bar
    cv2.rectangle(frame, (20, 100), (220, 112), (60,60,60), -1)
    cv2.rectangle(frame, (20, 100), (20 + int(200 * seq.hold_progress), 112), GOLD, -1)

    # Status message
    if seq.state == seq.WAITING:
        msg, colour = f"Show {config.SEQUENCE[0]} to begin", WHITE
    elif seq.state == seq.IN_PROGRESS:
        msg, colour = f"Next: {config.SEQUENCE[seq.index]}", GOLD
    elif seq.state == seq.SUCCESS:
        msg, colour = "SEQUENCE CORRECT", TEAL
    else:
        msg, colour = f"FAILED ({seq.fail_reason})", RED

    cv2.putText(frame, msg, (20, h - 80),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, colour, 2, AA)

def draw_vault(frame, title, items):
    h, w = frame.shape[:2]
    layer = frame.copy()
    cv2.rectangle(layer, (40, 60), (w - 40, h - 60), (50, 24, 18), -1)
    cv2.addWeighted(layer, 0.88, frame, 0.12, 0, frame)
    cv2.rectangle(frame, (40, 60), (w - 40, h - 60), GOLD, 2)
    cv2.putText(frame, title, (60, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.9, GOLD, 2, AA)
    y = 150
    for item in items[:5]:
        cv2.putText(frame, item["title"], (60, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, WHITE, 2, AA)
        cv2.putText(frame, item["text"][:50], (60, y + 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, GREY, 1, AA)
        y += 62