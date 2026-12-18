import cv2
import mediapipe as mp
import config


class HandTracker:
    def __init__(self):
        self._mp_hands = mp.solutions.hands
        self._drawer = mp.solutions.drawing_utils
        self._hands = self._mp_hands.Hands(
            max_num_hands=config.MAX_HANDS,
            min_detection_confidence=config.DETECTION_CONFIDENCE,
            min_tracking_confidence=config.TRACKING_CONFIDENCE,
        )
        self._last_result = None

    def process(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self._last_result = self._hands.process(rgb)
        if not self._last_result.multi_hand_landmarks:
            return None
        hand = self._last_result.multi_hand_landmarks[0]
        return [(lm.x, lm.y, lm.z) for lm in hand.landmark]

    def draw(self, frame):
        if self._last_result and self._last_result.multi_hand_landmarks:
            for hand in self._last_result.multi_hand_landmarks:
                self._drawer.draw_landmarks(
                    frame, hand, self._mp_hands.HAND_CONNECTIONS
                )

    def close(self):
        self._hands.close()