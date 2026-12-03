from django.core.validators import RegexValidator
from django.db import models

phone_validator = RegexValidator(
    r"^[0-9+\-\s()]{7,20}$",
    "Enter a valid mobile or WhatsApp number (7-20 digits/characters).",
)


class DemoRequest(models.Model):
    """Stores live demo and consultation requests submitted from the public website."""

    BUSINESS_TYPE_CHOICES = [
        ("grocery", "Grocery / Supermart"),
        ("restaurant_cafe", "Restaurant / Cafe"),
        ("bakery", "Bakery / Confectionery"),
        ("boutique", "Fashion / Boutique"),
        ("electronics", "Electronics / Mobile"),
        ("wholesale", "Wholesale / Distributor"),
        ("other", "Other Retail"),
    ]

    TIME_SLOT_CHOICES = [
        ("10:00-12:00", "10:00 AM - 12:00 PM"),
        ("12:00-14:00", "12:00 PM - 2:00 PM"),
        ("14:00-16:00", "2:00 PM - 4:00 PM"),
        ("16:00-18:00", "4:00 PM - 6:00 PM"),
    ]

    DEMO_MODE_CHOICES = [
        ("video", "Online Video Demo"),
        ("phone", "Phone Consultation"),
        ("in_person", "In-Store Visit"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    full_name = models.CharField(max_length=120)
    business_name = models.CharField(max_length=150)
    business_type = models.CharField(
        max_length=30, choices=BUSINESS_TYPE_CHOICES, default="grocery"
    )
    phone = models.CharField(max_length=25, validators=[phone_validator])
    email = models.EmailField(blank=True, null=True)
    preferred_date = models.DateField()
    preferred_time_slot = models.CharField(
        max_length=30, choices=TIME_SLOT_CHOICES, default="10:00-12:00"
    )
    demo_mode = models.CharField(
        max_length=20, choices=DEMO_MODE_CHOICES, default="video"
    )
    message = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="pending"
    )
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Demo Request"
        verbose_name_plural = "Demo Requests"

    def __str__(self):
        return f"{self.full_name} ({self.business_name}) - {self.preferred_date}"


class WebsitePopupAd(models.Model):
    """Promotional / ad banner design uploaded from Admin and shown as a split hero popup on '/'."""

    title = models.CharField(
        max_length=150,
        help_text="Main popup headline (e.g. 'Build Your Retail Edge').",
    )
    highlight_text = models.CharField(
        max_length=80,
        blank=True,
        help_text="Optional colored accent text appended to headline (e.g. 'in Minutes').",
    )
    badge_text = models.CharField(
        max_length=60,
        blank=True,
        help_text="Optional eyebrow pill above headline (e.g. '14-DAY FREE ACCESS').",
    )
    description = models.TextField(
        blank=True,
        help_text="Short promotional summary shown under the headline.",
    )
    image = models.ImageField(
        upload_to="website_popups/",
        help_text="Upload promotional poster, person, or product design (PNG, JPG, WebP).",
    )
    stat_1_title = models.CharField(
        max_length=40,
        blank=True,
        help_text="Optional highlight box 1 title (e.g. '14 Days').",
    )
    stat_1_subtitle = models.CharField(
        max_length=60,
        blank=True,
        help_text="Optional highlight box 1 subtitle (e.g. 'Free Full Trial').",
    )
    stat_2_title = models.CharField(
        max_length=40,
        blank=True,
        help_text="Optional highlight box 2 title (e.g. '0.2s Billing').",
    )
    stat_2_subtitle = models.CharField(
        max_length=60,
        blank=True,
        help_text="Optional highlight box 2 subtitle (e.g. 'PC, Tablet & POS').",
    )
    features_text = models.TextField(
        blank=True,
        help_text="Optional feature points, one per line (up to 6 shown in 2 columns).",
    )
    link_url = models.CharField(
        max_length=300,
        blank=True,
        help_text="Primary button / image click URL (e.g. /register/ or https://...).",
    )
    button_text = models.CharField(
        max_length=60,
        blank=True,
        help_text="Primary CTA button label (e.g. 'Start Free Trial').",
    )
    secondary_button_text = models.CharField(
        max_length=60,
        blank=True,
        help_text="Optional secondary button label (e.g. 'More Details').",
    )
    secondary_button_url = models.CharField(
        max_length=300,
        blank=True,
        help_text="Optional secondary button URL (e.g. /features/ or /pricing/).",
    )
    is_active = models.BooleanField(default=True)
    show_once_per_session = models.BooleanField(
        default=True,
        help_text="If enabled, closing the popup remembers it for the current browser session.",
    )
    delay_ms = models.PositiveIntegerField(
        default=400,
        help_text="Delay in milliseconds before showing the popup on page load.",
    )
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "-updated_at"]
        verbose_name = "Website Popup Ad"
        verbose_name_plural = "Website Popup Ads"

    def __str__(self):
        state = "Active" if self.is_active else "Inactive"
        return f"{self.title} ({state})"

    @staticmethod
    def _clean_url(raw):
        val = (raw or "").strip()
        if val.startswith(("http://", "https://", "/")):
            return val
        return ""

    @property
    def safe_link_url(self):
        return self._clean_url(self.link_url)

    @property
    def safe_secondary_url(self):
        return self._clean_url(self.secondary_button_url)

    @property
    def features_list(self):
        return [line.strip() for line in (self.features_text or "").splitlines() if line.strip()][:6]


class TrustedPartner(models.Model):
    """Partner / brand logo cards managed in Admin and displayed in the Trusted Work & Partners strip."""

    name = models.CharField(max_length=120)
    subtitle = models.CharField(
        max_length=140,
        blank=True,
        help_text="Short category or platform tagline (e.g. 'Supermarket & Retail').",
    )
    logo = models.ImageField(
        upload_to="website_partners/",
        help_text="Upload brand or store logo (PNG, JPG, WebP, SVG).",
    )
    website_url = models.CharField(
        max_length=300,
        blank=True,
        help_text="Optional URL when clicking the partner card (e.g. https://...).",
    )
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "-created_at"]
        verbose_name = "Trusted Partner"
        verbose_name_plural = "Trusted Partners"

    def __str__(self):
        return self.name

    @property
    def safe_website_url(self):
        val = (self.website_url or "").strip()
        if val.startswith(("http://", "https://", "/")):
            return val
        return ""


class TrustedPartnersSection(models.Model):
    """Admin-editable heading, stats pills, and visibility for the Trusted Work & Partners section."""

    eyebrow = models.CharField(max_length=80, default="Trusted Work & Partners")
    heading_prefix = models.CharField(max_length=120, default="Brands & Stores Powered by")
    heading_highlight = models.CharField(max_length=60, default="Kelra")
    stat_1_value = models.CharField(max_length=30, default="200+")
    stat_1_label = models.CharField(max_length=60, default="Happy Stores")
    stat_2_value = models.CharField(max_length=30, default="99.9%")
    stat_2_label = models.CharField(max_length=60, default="Checkout Uptime")
    stat_3_value = models.CharField(max_length=30, default="12+")
    stat_3_label = models.CharField(max_length=60, default="Core Modules")
    is_active = models.BooleanField(default=True, help_text="Uncheck to hide the entire Trusted Partners section.")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Trusted Partners Section"
        verbose_name_plural = "Trusted Partners Section Settings"

    def __str__(self):
        return f"{self.heading_prefix} {self.heading_highlight}".strip()

