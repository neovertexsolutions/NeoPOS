def get_store(request):
    """Vendor ka Store. NeoPOS me link hai: user -> profile -> store."""
    store = getattr(request, "store", None)
    if store is not None:
        return store
    user = getattr(request, "user", None)
    if user is None or not getattr(user, "is_authenticated", False):
        return None
    profile = getattr(user, "profile", None)   # profile na ho to None
    return getattr(profile, "store", None)


def can_edit_business(user):
    """Business setup kaun khol sakta hai. Apne roles ke hisaab se badal sakte ho."""
    if not getattr(user, "is_authenticated", False):
        return False
    role = str(getattr(user, "role", "admin")).lower()
    return role in {"admin", "owner", "manager"}