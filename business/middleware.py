from django.conf import settings
from django.shortcuts import redirect
from django.urls import Resolver404, resolve

from .models import BusinessProfile
from .utils import can_edit_business, get_store

# URL names that must stay reachable while setup is incomplete.
# Add your own via settings.BUSINESS_SETUP_EXEMPT_URL_NAMES.
DEFAULT_EXEMPT = {"business:setup", "login", "logout"}


class BusinessSetupRequiredMiddleware:
    """
    After login, a vendor whose Business setup is incomplete is sent to the
    setup page before they can open anything else.

    Place it AFTER AuthenticationMiddleware and your store-scope middleware.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.exempt = DEFAULT_EXEMPT | set(
            getattr(settings, "BUSINESS_SETUP_EXEMPT_URL_NAMES", [])
        )

    def __call__(self, request):
        if self._must_redirect(request):
            return redirect("business:setup")
        return self.get_response(request)

    def _must_redirect(self, request):
        # Only intercept normal page loads, not form posts, HTMX or fetch calls.
        if request.method not in ("GET", "HEAD"):
            return False
        if request.headers.get("x-requested-with") == "XMLHttpRequest" or request.headers.get("HX-Request"):
            return False

        user = getattr(request, "user", None)
        if not user or not user.is_authenticated or not can_edit_business(user):
            return False

        path = request.path
        for prefix in (settings.STATIC_URL, getattr(settings, "MEDIA_URL", None), "/admin/"):
            if prefix and path.startswith(prefix):
                return False
        try:
            if resolve(request.path_info).view_name in self.exempt:
                return False
        except Resolver404:
            return False

        store = get_store(request)
        if store is None:  # superusers / platform admins have no store
            return False

        # Cached in the session so this costs one query only until setup is done.
        if request.session.get("business_setup_ok") == store.pk:
            return False

        done = BusinessProfile.objects.filter(store=store, is_setup_complete=True).exists()
        if done:
            request.session["business_setup_ok"] = store.pk
            return False
        return True
