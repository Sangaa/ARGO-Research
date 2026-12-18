def admit(user, token):
    if user is not None and token == "ok" and len(user) < 9:
        return True
    return False
