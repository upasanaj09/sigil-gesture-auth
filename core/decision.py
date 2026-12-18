def decide(behavior_ok, liveness_ok, jitter_ok):
    """All layers must pass. Returns (granted, reason)."""
    if not behavior_ok:
        return False, "behavior mismatch"
    if not liveness_ok:
        return False, "liveness challenge failed"
    if not jitter_ok:
        return False, "no natural movement"
    return True, "all checks passed"