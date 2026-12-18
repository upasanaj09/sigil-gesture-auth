#Camera
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# MediaPipe
MAX_HANDS = 1
DETECTION_CONFIDENCE = 0.7
TRACKING_CONFIDENCE = 0.7

# Gesture recognition
EXTEND_RATIO = 1.15   # finger counts as "up" if tip is this much farther from wrist than its middle joint

# Sequence
SEQUENCE = ["FIST", "VICTORY", "PALM"]
STABLE_FRAMES = 6          # frames a gesture must be seen in a row to count
STEP_TIMEOUT = 5.0         # seconds allowed between confirmed steps
RESULT_HOLD_SECONDS = 1.5  # how long SUCCESS / FAILED stays on screen
PRE_BUFFER_FRAMES = 45     # frames kept before step 1 so its start isn't lost

# Enrollment
TRUSTED_FEATURES = [
    "palm_proportion", "mean_speed", "speed_variation",
    "mean_finger_rate", "peak_finger_rate", "peak_speed", "hold_victory",
]
ENROLL_SAMPLES = 15
MIN_STD_RATIO = 0.05      # std is never allowed below 5% of the mean
PROFILE_PATH = "data/templates/profile.enc"
LEGACY_PROFILE_PATH="data/templates/profile.json"

# Verification
FEATURE_WEIGHTS = {
    "palm_proportion": 1.0,
    "mean_speed": 1.0,
    "speed_variation": 1.0,
    "mean_finger_rate": 1.0,
    "peak_finger_rate": 1.0,
    "peak_speed": 0.3,      # very noisy in enrollment
    "hold_victory": 0.5,    # weak separator
}
Z_CAP = 4.0
ACCEPT_THRESHOLD = 1.7      # provisional, we'll tune it from data
SCORE_LOG = "data/logs/scores.csv"

# Liveness
CHALLENGE_TIMEOUT = 5.0     # seconds to respond
CHALLENGE_POOL = ["POINT", "THREE"]
MIN_REACTION = 0.2          # faster than this isn't human (pre-recorded?)
JITTER_MIN = 0.0            # provisional: tune after seeing your real values
LIVENESS_LOG = "data/logs/liveness.csv"

# Duress, vault, events
DURESS_GESTURE = "ROCK"
VAULT_PATH = "data/vault/vault.enc"
VAULT_SHOW_SECONDS = 6
EVENT_LOG = "data/logs/events.log"