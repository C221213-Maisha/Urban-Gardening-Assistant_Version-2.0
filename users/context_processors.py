from .auth import get_current_farmer


def farmer(request):
    """Makes {{ current_farmer }} available in every template (None when logged out)."""
    return {"current_farmer": get_current_farmer(request)}
