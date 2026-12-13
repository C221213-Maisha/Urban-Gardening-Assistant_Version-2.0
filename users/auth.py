"""Log-in sessions for Farmer accounts.

Farmers are not Django admin users, so this keeps a small session of its own:
the farmer's id is stored in the (server-side) session after a correct password,
the session id is replaced at log-in so an old id cannot be reused, and log-out
deletes the whole session.
"""
from functools import wraps

from django.conf import settings
from django.core.cache import cache
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme, urlencode

from .models import Farmer

SESSION_KEY = "farmer_id"

# Failed log-ins allowed before a pause, per phone number and per network address.
MAX_FAILS_PER_PHONE = getattr(settings, "LOGIN_MAX_FAILS_PER_PHONE", 5)
MAX_FAILS_PER_IP = getattr(settings, "LOGIN_MAX_FAILS_PER_IP", 20)
LOCKOUT_SECONDS = getattr(settings, "LOGIN_LOCKOUT_SECONDS", 15 * 60)


def login_farmer(request, farmer):
    request.session.cycle_key()          # new session id: blocks session fixation
    request.session[SESSION_KEY] = farmer.pk
    request._current_farmer = farmer


def logout_farmer(request):
    request.session.flush()              # delete the session and its cookie value
    request._current_farmer = None


def get_current_farmer(request):
    """The logged-in Farmer, or None. Looked up once per request."""
    if not hasattr(request, "_current_farmer"):
        farmer_id = request.session.get(SESSION_KEY)
        request._current_farmer = Farmer.objects.filter(pk=farmer_id).first() if farmer_id else None
    return request._current_farmer


def farmer_required(view):
    """Send visitors who are not logged in to the log-in page, then back here."""
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if get_current_farmer(request) is None:
            return redirect(reverse("login") + "?" + urlencode({"next": request.get_full_path()}))
        return view(request, *args, **kwargs)
    return wrapped


def safe_next(request, fallback="dashboard_after_login"):
    """Where to go after log-in: the ?next= page if it is on this site, else My garden."""
    target = request.POST.get("next") or request.GET.get("next") or ""
    if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()},
                                                   require_https=request.is_secure()):
        return target
    return reverse(fallback)


# ---------- limit on log-in attempts ----------

def _client_ip(request):
    # REMOTE_ADDR only: X-Forwarded-For can be typed by anyone, so it is not trusted here.
    return request.META.get("REMOTE_ADDR", "unknown")


def _keys(request, phone):
    return f"login-fail:phone:{phone}", f"login-fail:ip:{_client_ip(request)}"


def is_locked_out(request, phone):
    phone_key, ip_key = _keys(request, phone)
    return cache.get(phone_key, 0) >= MAX_FAILS_PER_PHONE or cache.get(ip_key, 0) >= MAX_FAILS_PER_IP


def record_failure(request, phone):
    for key in _keys(request, phone):
        try:
            cache.incr(key)
        except ValueError:               # first failure: the key does not exist yet
            cache.set(key, 1, LOCKOUT_SECONDS)


def clear_failures(request, phone):
    cache.delete_many(list(_keys(request, phone)))
