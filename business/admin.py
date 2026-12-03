from django.contrib import admin

from .models import BusinessProfile


@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    list_display = ("restaurant_name", "store", "city", "phone", "is_setup_complete", "updated_at")
    list_filter = ("is_setup_complete", "business_type")
    search_fields = ("restaurant_name", "legal_name", "phone", "tax_id")
    readonly_fields = ("is_setup_complete", "created_at", "updated_at")
