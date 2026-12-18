# SIGIL: Your Signature Symbol

Behavioral biometric authentication using hand gestures. An MCA Cybersecurity project.

SIGIL unlocks with a three-gesture sequence (fist, two fingers, open palm) shown to a
webcam, and also checks **how** the sequence is performed (speed, finger movement, timing).

## Features
- Hand tracking with MediaPipe, rule-based gesture recognition
- Behavioral profile built at enrolment, compared at login
- Random liveness challenge (POINT / THREE pose)
- Profile and vault encrypted with a passphrase (scrypt + Fernet)
- Duress gesture that opens a decoy vault and logs a silent event
- HMAC hash-chained, tamper-evident event log

## Status
Working prototype. Evaluation is initial and small-sample; see the report in `docs/`.
Against a practised imitator the current features separate people only weakly.

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
Type your passphrase in the terminal, then click the camera window.
Keys: `e` enrol | `a` add session | `1-5` test modes | `0` login | `q` quit.

## Privacy
Hand-movement data is biometric. The `data/` folder is git-ignored; do not commit it.

