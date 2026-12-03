from django.contrib import admin
from django.utils.html import format_html

from .models import DemoRequest, TrustedPartner, TrustedPartnersSection, WebsitePopupAd


@admin.register(DemoRequest)
class DemoRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "full_name",
        "business_name",
        "phone",
        "business_type",
        "preferred_date",
        "preferred_time_slot",
        "demo_mode",
        "status",
        "status_badge",
        "created_at",
    )
    list_filter = ("status", "demo_mode", "business_type", "preferred_date", "created_at")
    search_fields = ("full_name", "business_name", "phone", "email", "message")
    list_editable = ("status",)
    date_hierarchy = "preferred_date"
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
    actions = ("mark_confirmed", "mark_completed", "mark_cancelled")

    fieldsets = (
        (
            "Contact & Business Info",
            {
                "fields": (
                    "full_name",
                    "business_name",
                    "business_type",
                    "phone",
                    "email",
                )
            },
        ),
        (
            "Scheduled Demo",
            {
                "fields": (
                    "preferred_date",
                    "preferred_time_slot",
                    "demo_mode",
                    "message",
                )
            },
        ),
        (
            "Admin Workflow",
            {
                "fields": (
                    "status",
                    "admin_notes",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Status Badge")
    def status_badge(self, obj):
        colors = {
            "pending": ("#fef3c7", "#92400e"),
            "confirmed": ("#dbeafe", "#1e40af"),
            "completed": ("#d1fae5", "#065f46"),
            "cancelled": ("#fee2e2", "#991b1b"),
        }
        bg, fg = colors.get(obj.status, ("#f1f5f9", "#334155"))
        return format_html(
            '<span style="background:{};color:{};padding:3px 10px;border-radius:9999px;font-size:11px;font-weight:700;">{}</span>',
            bg,
            fg,
            obj.get_status_display(),
        )

    @admin.action(description="Mark selected demos as Confirmed")
    def mark_confirmed(self, request, queryset):
        updated = queryset.update(status="confirmed")
        self.message_user(request, f"{updated} demo request(s) marked as Confirmed.")

    @admin.action(description="Mark selected demos as Completed")
    def mark_completed(self, request, queryset):
        updated = queryset.update(status="completed")
        self.message_user(request, f"{updated} demo request(s) marked as Completed.")

    @admin.action(description="Mark selected demos as Cancelled")
    def mark_cancelled(self, request, queryset):
        updated = queryset.update(status="cancelled")
        self.message_user(request, f"{updated} demo request(s) marked as Cancelled.")


@admin.register(WebsitePopupAd)
class WebsitePopupAdAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "image_thumb",
        "title",
        "is_active",
        "start_date",
        "end_date",
        "show_once_per_session",
        "display_order",
        "updated_at",
    )
    list_display_links = ("id", "image_thumb", "title")
    list_editable = ("is_active", "show_once_per_session", "display_order")
    list_filter = ("is_active", "show_once_per_session", "created_at")
    search_fields = ("title", "badge_text", "link_url", "button_text")
    readonly_fields = ("image_preview", "created_at", "updated_at")
    ordering = ("display_order", "-updated_at")

    fieldsets = (
        (
            "Ad Design & Copy",
            {
                "fields": (
                    "badge_text",
                    "title",
                    "highlight_text",
                    "description",
                    "image",
                    "image_preview",
                )
            },
        ),
        (
            "Highlight Cards & Feature Points",
            {
                "fields": (
                    ("stat_1_title", "stat_1_subtitle"),
                    ("stat_2_title", "stat_2_subtitle"),
                    "features_text",
                )
            },
        ),
        (
            "Buttons & Click Actions",
            {
                "fields": (
                    ("button_text", "link_url"),
                    ("secondary_button_text", "secondary_button_url"),
                )
            },
        ),
        (
            "Display & Schedule Settings",
            {
                "fields": (
                    "is_active",
                    "show_once_per_session",
                    "delay_ms",
                    "display_order",
                    "start_date",
                    "end_date",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Design")
    def image_thumb(self, obj):
        if not obj.image:
            return "-"
        return format_html(
            '<img src="{}" alt="{}" style="width:64px;height:40px;object-fit:cover;border-radius:6px;border:1px solid #cbd5e1;" />',
            obj.image.url,
            obj.title,
        )

    @admin.display(description="Uploaded Design Preview")
    def image_preview(self, obj):
        if not obj.image:
            return "Upload an image and save to preview."
        return format_html(
            '<img src="{}" alt="{}" style="max-width:340px;max-height:240px;border-radius:10px;border:1px solid #cbd5e1;box-shadow:0 4px 12px rgba(0,0,0,0.08);" />',
            obj.image.url,
            obj.title,
        )


@admin.register(TrustedPartner)
class TrustedPartnerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "logo_thumb",
        "name",
        "subtitle",
        "is_active",
        "display_order",
        "updated_at",
    )
    list_display_links = ("id", "logo_thumb", "name")
    list_editable = ("is_active", "display_order")
    list_filter = ("is_active", "created_at")
    search_fields = ("name", "subtitle", "website_url")
    readonly_fields = ("logo_preview", "created_at", "updated_at")
    ordering = ("display_order", "-created_at")

    fieldsets = (
        (
            "Partner Brand Details",
            {
                "fields": (
                    "name",
                    "subtitle",
                    "logo",
                    "logo_preview",
                    "website_url",
                )
            },
        ),
        (
            "Visibility & Order",
            {
                "fields": (
                    "is_active",
                    "display_order",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Logo")
    def logo_thumb(self, obj):
        if not obj.logo:
            return "-"
        return format_html(
            '<img src="{}" alt="{}" style="width:40px;height:40px;object-fit:cover;border-radius:10px;border:1px solid #cbd5e1;" />',
            obj.logo.url,
            obj.name,
        )

    @admin.display(description="Logo Preview")
    def logo_preview(self, obj):
        if not obj.logo:
            return "Upload a logo image and save to preview."
        return format_html(
            '<img src="{}" alt="{}" style="max-width:160px;max-height:120px;border-radius:12px;border:1px solid #cbd5e1;padding:6px;background:#fff;" />',
            obj.logo.url,
            obj.name,
        )


@admin.register(TrustedPartnersSection)
class TrustedPartnersSectionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "eyebrow",
        "heading_prefix",
        "heading_highlight",
        "stat_1_value",
        "stat_2_value",
        "stat_3_value",
        "is_active",
        "updated_at",
    )
    list_editable = ("is_active",)
    readonly_fields = ("updated_at",)
    fieldsets = (
        (
            "Section Header",
            {
                "fields": (
                    "eyebrow",
                    ("heading_prefix", "heading_highlight"),
                    "is_active",
                )
            },
        ),
        (
            "Right-Side Stat Pills",
            {
                "fields": (
                    ("stat_1_value", "stat_1_label"),
                    ("stat_2_value", "stat_2_label"),
                    ("stat_3_value", "stat_3_label"),
                    "updated_at",
                )
            },
        ),
    )
