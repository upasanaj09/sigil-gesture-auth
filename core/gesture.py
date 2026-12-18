from math import dist
import config

WRIST = 0
FINGER_TIPS = [8, 12, 16, 20]    # index, middle, ring, pinky
FINGER_MIDS = [6, 10, 14, 18]    # middle joint (PIP) of each finger


def fingers_up(lm):
    """Return [thumb, index, middle, ring, pinky] as booleans."""
    wrist = lm[WRIST][:2]
    states = []

    # Thumb: extended if its tip is farther from the pinky base than its joint is
    pinky_base = lm[17][:2]
    states.append(dist(lm[4][:2], pinky_base) > dist(lm[3][:2], pinky_base))

    # Other fingers: extended if tip is clearly farther from the wrist than the mid joint
    for tip, mid in zip(FINGER_TIPS, FINGER_MIDS):
        tip_d = dist(lm[tip][:2], wrist)
        mid_d = dist(lm[mid][:2], wrist)
        states.append(tip_d > mid_d * config.EXTEND_RATIO)

    return states


def classify(lm):
    """Return FIST, VICTORY, PALM, UNKNOWN, or NONE."""
    if lm is None:
        return "NONE"

    thumb, index, middle, ring, pinky = fingers_up(lm)

    if not (index or middle or ring or pinky):
        return "FIST"
    if index and middle and not ring and not pinky:
        return "VICTORY"
    if index and middle and ring and pinky:
        return "PALM"
    if index and not (middle or ring or pinky):
        return "POINT"
    if index and middle and ring and not pinky:
        return "THREE"
    if index and pinky and not (middle or ring):
        return "ROCK"
    return "UNKNOWN"