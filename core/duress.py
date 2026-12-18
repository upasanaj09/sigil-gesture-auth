def route(challenge, granted):
    """Decide which vault to open: 'real', 'decoy' or 'denied'."""
    if not granted:
        return "denied"
    return "decoy" if challenge.duress else "real"