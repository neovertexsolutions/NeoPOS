from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from .forms import BusinessProfileForm
from .models import BusinessProfile
from .utils import can_edit_business, get_store


def _defaults_for_new_profile(store, user):
    """Pehli baar BusinessProfile banate waqt purane Profile ke business fields se bharo."""
    data = {"restaurant_name": getattr(store, "name", "") or ""}
    legacy = getattr(user, "profile", None)
    if legacy is None:
        return data
    address = " ".join((legacy.business_address or "").split())  # newlines hatao
    data.update({
        "restaurant_name": legacy.business_name or data["restaurant_name"],
        "address_line": address[:200],
        "phone": (legacy.business_phone or "")[:20],
        "email": legacy.business_email or "",
        "currency_symbol": (legacy.currency_symbol or "Rs.")[:6],
        "invoice_prefix": ((legacy.invoice_prefix or "INV").rstrip("-") or "INV")[:10],
    })
    if legacy.gstin:
        data.update(
            is_tax_registered=True,
            tax_id=legacy.gstin[:30],
            tax_rate=legacy.default_tax_rate,
        )
    if legacy.receipt_footer:
        data["footer_note"] = legacy.receipt_footer[:200]
    return data


@login_required
@require_http_methods(["GET", "POST"])
def business_setup(request):
    store = get_store(request)
    if store is None:
        return HttpResponseForbidden(
            "Your account is not linked to a store. Please contact support."
        )
    if not can_edit_business(request.user):
        role = getattr(request.user, "role", "unknown")
        return HttpResponseForbidden(
            f"Your role ({role}) cannot edit business details. Ask the store admin."
        )

    profile, _ = BusinessProfile.objects.get_or_create(
        store=store,
        defaults=_defaults_for_new_profile(store, request.user),
    )
    was_complete = profile.is_setup_complete

    if request.method == "POST":
        form = BusinessProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            request.session["business_setup_ok"] = store.pk
            if not was_complete:
                # Pehli baar setup poora hua: app me bhejo.
                return redirect(getattr(settings, "BUSINESS_SETUP_DONE_URL", "/"))
            return redirect(f"{reverse('business:setup')}?saved=1")
    else:
        form = BusinessProfileForm(instance=profile)

    return render(
        request,
        "business/setup.html",
        {
            "form": form,
            "profile": profile,
            "is_onboarding": not was_complete,
            "saved": request.GET.get("saved") == "1",
        },
    )