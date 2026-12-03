import json
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import UpgradeRequest
from customers.models import Customer
from products.models import Product
from purchases.models import Purchase
from sales.models import Sale

from .forms import DemoRequestForm
from .models import DemoRequest, TrustedPartner, TrustedPartnersSection, WebsitePopupAd


def _get_active_popup_ad():
    today = timezone.localdate()
    return (
        WebsitePopupAd.objects.filter(is_active=True)
        .exclude(image='')
        .filter(Q(start_date__isnull=True) | Q(start_date__lte=today))
        .filter(Q(end_date__isnull=True) | Q(end_date__gte=today))
        .order_by('display_order', '-updated_at')
        .first()
    )


def _demo_modal_context():
    return {
        'demo_business_types': DemoRequest.BUSINESS_TYPE_CHOICES,
        'demo_time_slots': DemoRequest.TIME_SLOT_CHOICES,
        'demo_modes': DemoRequest.DEMO_MODE_CHOICES,
        'demo_min_date': timezone.localdate().isoformat(),
    }


def home_landing(request):
    """Marketing Landing Page (Section 15)"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    ctx = _demo_modal_context()
    ctx['hero_popup_ad'] = _get_active_popup_ad()
    ctx['partners_section'] = TrustedPartnersSection.objects.order_by('-updated_at').first()
    ctx['trusted_partners'] = TrustedPartner.objects.filter(is_active=True).order_by('display_order', '-created_at')
    return render(request, 'website/index.html', ctx)


@require_POST
def book_demo_view(request):
    """Persist a live demo booking request submitted via modal or contact form."""
    if request.content_type and 'application/json' in request.content_type:
        try:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        except (ValueError, UnicodeDecodeError):
            return JsonResponse(
                {'ok': False, 'errors': {'__all__': ['Invalid request payload.']}},
                status=400,
            )
    else:
        payload = request.POST

    form = DemoRequestForm(payload)
    if not form.is_valid():
        errors = {
            field: [str(msg) for msg in msgs]
            for field, msgs in form.errors.items()
        }
        return JsonResponse({'ok': False, 'errors': errors}, status=400)

    demo = form.save()
    return JsonResponse(
        {
            'ok': True,
            'id': demo.id,
            'message': 'Your demo has been scheduled. Our team will reach out shortly!',
            'data': {
                'full_name': demo.full_name,
                'business_name': demo.business_name,
                'business_type': demo.get_business_type_display(),
                'preferred_date': demo.preferred_date.strftime('%b %d, %Y'),
                'preferred_time_slot': demo.get_preferred_time_slot_display(),
                'demo_mode': demo.get_demo_mode_display(),
            },
        },
        status=201,
    )


def about_page(request):
    """About page"""
    return render(request, 'website/about.html')


def features_page(request):
    """Dedicated Features page"""
    return render(request, 'website/features.html', _demo_modal_context())


def pricing_page(request):
    """Pricing page"""
    return render(request, 'website/pricing.html', _demo_modal_context())


def contact_page(request):
    """Contact page"""
    return render(request, 'website/contact.html', _demo_modal_context())


def pos_showcase_page(request):
    """POS showcase page"""
    return render(request, 'website/pos_showcase.html', _demo_modal_context())


@login_required
def dashboard_view(request):
    """Main System Dashboard (Section 3)"""
    today = timezone.now().date()

    # 1. Today's Sales & Orders
    today_sales_qs = Sale.objects.filter(created_at__date=today, cashier=request.user)
    today_sales_total = today_sales_qs.aggregate(Sum('total'))['total__sum'] or 0
    today_orders_count = today_sales_qs.count()

    # 2. Total Products
    total_products_count = Product.objects.filter(is_active=True, created_by=request.user).count()

    # 3. Total Customers
    total_customers_count = Customer.objects.filter(created_by=request.user).count()

    # 4. Low Stock
    all_products = Product.objects.filter(is_active=True, created_by=request.user).select_related('category')
    low_stock_products = [p for p in all_products if p.stock <= p.minimum_stock]
    low_stock_count = len(low_stock_products)

    # 5. Recent Sales (last 8)
    recent_sales = Sale.objects.filter(cashier=request.user).select_related('customer', 'cashier').order_by('-created_at')[:8]

    # 6. Sales Chart data (Last 7 Days)
    chart_labels = []
    chart_sales = []
    chart_orders = []

    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        chart_labels.append(day.strftime('%a (%b %d)'))
        day_qs = Sale.objects.filter(created_at__date=day, cashier=request.user)
        chart_sales.append(float(day_qs.aggregate(Sum('total'))['total__sum'] or 0))
        chart_orders.append(day_qs.count())

    return render(request, 'dashboard.html', {
        'today_sales_total': today_sales_total,
        'today_orders_count': today_orders_count,
        'total_products_count': total_products_count,
        'low_stock_count': low_stock_count,
        'total_customers_count': total_customers_count,
        'recent_sales': recent_sales,
        'low_stock_products': low_stock_products[:8],
        'chart_labels': chart_labels,
        'chart_sales': chart_sales,
        'chart_orders': chart_orders,
        'latest_upgrade_request': request.user.upgrade_requests.first(),
    })

def privacy_policy(request):
    """Privacy Policy Page"""
    return render(request, 'website/privacy.html')

def terms_of_service(request):
    """Terms of Service Page"""
    return render(request, 'website/terms.html')

def security(request):
    """Security Architecture & Data Protection Page"""
    return render(request, 'website/security.html')

def hardware_support(request):
    """Hardware Compatibility & Setup Guide Page"""
    return render(request, 'website/hardware.html')
