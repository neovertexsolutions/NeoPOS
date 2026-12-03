from .models import BusinessProfile
from .utils import get_store


def business_profile(request):
    """Makes `business_profile` available in every template (sidebar name, logo...)."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {}
    if not hasattr(request, "_business_profile"):
        store = get_store(request)
        request._business_profile = (
            BusinessProfile.objects.filter(store=store).first() if store else None
        )
    return {"business_profile": request._business_profile}
