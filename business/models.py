from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

phone_validator = RegexValidator(
    r"^[0-9+\-\s()]{7,20}$",
    "Enter a valid phone number (digits, +, -, spaces and brackets only).",
)
prefix_validator = RegexValidator(
    r"^[A-Za-z0-9-]{1,10}$",
    "Use up to 10 letters, numbers or hyphens.",
)


def business_image_path(instance, filename):
    return f"business/{instance.store_id}/{filename}"


class BusinessProfile(models.Model):
    """
    One row per Store (vendor). Everything a restaurant needs to print on its
    bills lives here. Edited from Settings > Business setup.
    """

    BUSINESS_TYPES = [
        ("restaurant", "Restaurant"),
        ("cafe", "Cafe"),
        ("fast_food", "Fast food / QSR"),
        ("cloud_kitchen", "Cloud kitchen"),
        ("bakery", "Bakery / sweet shop"),
        ("bar", "Bar / lounge"),
        ("food_truck", "Food truck / stall"),
        ("other", "Other"),
    ]
    TAX_LABELS = [
        ("PAN", "PAN"),
        ("VAT", "VAT"),
        ("GSTIN", "GSTIN"),
        ("TIN", "TIN"),
        ("OTHER", "Other"),
    ]
    PAPER_SIZES = [
        ("58mm", "58 mm thermal"),
        ("80mm", "80 mm thermal"),
        ("A4", "A4 sheet"),
    ]

    # Fields that must be filled before the vendor can start billing.
    REQUIRED_FOR_SETUP = ("restaurant_name", "address_line", "city", "phone")

    # Link to the vendor. Change the string if your Store model lives elsewhere.
    store = models.OneToOneField(
        "profiles.Store", on_delete=models.CASCADE, related_name="business"
    )
    is_setup_complete = models.BooleanField(default=False, editable=False)

    # 1. Restaurant details
    restaurant_name = models.CharField("Restaurant name", max_length=120)
    legal_name = models.CharField(
        "Registered business name", max_length=150, blank=True,
        help_text="Only if different from the restaurant name.",
    )
    business_type = models.CharField(
        max_length=20, choices=BUSINESS_TYPES, default="restaurant"
    )
    tagline = models.CharField(max_length=120, blank=True)
    logo = models.ImageField(upload_to=business_image_path, blank=True, null=True)

    # 2. Contact and address
    address_line = models.CharField("Street address", max_length=200)
    city = models.CharField(max_length=80)
    state_province = models.CharField("State / province", max_length=80, blank=True)
    postal_code = models.CharField("Postal code", max_length=12, blank=True)
    country = models.CharField(max_length=60, blank=True, default="")
    phone = models.CharField(max_length=20, validators=[phone_validator])
    email = models.EmailField(blank=True)
    website = models.CharField(max_length=120, blank=True)

    # 3. Tax and charges
    is_tax_registered = models.BooleanField(
        "My business is tax registered", default=False,
        help_text="Tick this if you have a PAN, VAT or GST number to show on bills.",
    )
    tax_label = models.CharField(
        "Tax ID type", max_length=10, choices=TAX_LABELS, default="PAN"
    )
    tax_id = models.CharField("Tax ID number", max_length=30, blank=True)
    food_license_no = models.CharField(
        "Food license no. (FSSAI etc.)", max_length=30, blank=True
    )
    tax_rate = models.DecimalField(
        "Tax rate (%)", max_digits=5, decimal_places=2, default=Decimal("0"),
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Charged on every bill. Leave 0 if you do not charge tax.",
    )
    tax_inclusive = models.BooleanField(
        "Menu prices already include tax", default=False
    )
    service_charge_percent = models.DecimalField(
        "Service charge (%)", max_digits=5, decimal_places=2, default=Decimal("0"),
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    # 4. Bill and invoice
    invoice_title = models.CharField(max_length=30, default="Invoice")
    invoice_prefix = models.CharField(
        max_length=10, default="INV", validators=[prefix_validator],
        help_text="Bill numbers will look like INV-20261125-7F9B91.",
    )
    currency_symbol = models.CharField(max_length=6, default="Rs.")
    paper_size = models.CharField(max_length=5, choices=PAPER_SIZES, default="80mm")
    header_note = models.CharField(
        "Note under the address", max_length=200, blank=True
    )
    footer_note = models.CharField(
        "Footer message", max_length=200, default="Thank you for dining with us!",
        blank=True,
    )
    show_logo = models.BooleanField("Show logo", default=True)
    show_phone = models.BooleanField("Show phone", default=True)
    show_email = models.BooleanField("Show email", default=False)
    show_website = models.BooleanField("Show website", default=False)
    show_tax_breakup = models.BooleanField("Show tax and service charge lines", default=True)

    # 5. Operations
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    enable_dine_in = models.BooleanField("Dine-in", default=True)
    enable_takeaway = models.BooleanField("Takeaway", default=True)
    enable_delivery = models.BooleanField("Delivery", default=False)

    # 6. Payments
    accept_cash = models.BooleanField("Cash", default=True)
    accept_card = models.BooleanField("Card", default=False)
    accept_digital = models.BooleanField("Digital wallet / QR", default=False)
    payment_qr = models.ImageField(
        "Payment QR image", upload_to=business_image_path, blank=True, null=True
    )
    show_payment_qr = models.BooleanField("Print payment QR on bills", default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "business profile"

    def __str__(self):
        return self.restaurant_name or f"Business of store {self.store_id}"

    # ---- validation -------------------------------------------------
    def clean(self):
        errors = {}
        if self.is_tax_registered and not (self.tax_id or "").strip():
            errors["tax_id"] = "Enter your tax ID number or untick 'tax registered'."
        if not (self.enable_dine_in or self.enable_takeaway or self.enable_delivery):
            errors["enable_dine_in"] = "Turn on at least one order type."
        if not (self.accept_cash or self.accept_card or self.accept_digital):
            errors["accept_cash"] = "Turn on at least one payment method."
        if errors:
            raise ValidationError(errors)

    def missing_required(self):
        return [
            f for f in self.REQUIRED_FOR_SETUP if not str(getattr(self, f) or "").strip()
        ]

    def save(self, *args, **kwargs):
        self.is_setup_complete = not self.missing_required()
        if kwargs.get("update_fields") is not None:
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"is_setup_complete"}
        super().save(*args, **kwargs)

    # ---- invoice helpers --------------------------------------------
    @property
    def full_address(self):
        parts = [self.address_line, self.city, self.state_province, self.postal_code]
        return ", ".join(p.strip() for p in parts if p and p.strip())

    def invoice_snapshot(self):
        """
        Plain dict stored on each invoice at the moment of sale, so editing the
        business setup later never changes old bills. Respects the show_*
        switches: hidden items come out as empty strings.
        """
        return {
            "name": self.restaurant_name,
            "legal_name": self.legal_name,
            "tagline": self.tagline,
            "logo_url": self.logo.url if (self.logo and self.show_logo) else "",
            "address": self.full_address,
            "phone": self.phone if self.show_phone else "",
            "email": self.email if self.show_email else "",
            "website": self.website if self.show_website else "",
            "tax_label": self.tax_label,
            "tax_id": self.tax_id if self.is_tax_registered else "",
            "food_license_no": self.food_license_no,
            "title": self.invoice_title,
            "header_note": self.header_note,
            "footer_note": self.footer_note,
            "paper_size": self.paper_size,
            "currency": self.currency_symbol,
            "tax_rate": str(self.tax_rate),
            "tax_inclusive": self.tax_inclusive,
            "service_charge_percent": str(self.service_charge_percent),
            "show_tax_breakup": self.show_tax_breakup,
            "payment_qr_url": (
                self.payment_qr.url if (self.payment_qr and self.show_payment_qr) else ""
            ),
        }
