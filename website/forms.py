from django import forms
from django.utils import timezone

from .models import DemoRequest


class DemoRequestForm(forms.ModelForm):
    class Meta:
        model = DemoRequest
        fields = [
            "full_name",
            "business_name",
            "business_type",
            "phone",
            "email",
            "preferred_date",
            "preferred_time_slot",
            "demo_mode",
            "message",
        ]

    def clean_full_name(self):
        value = (self.cleaned_data.get("full_name") or "").strip()
        if not value:
            raise forms.ValidationError("Please enter your full name.")
        return value

    def clean_business_name(self):
        value = (self.cleaned_data.get("business_name") or "").strip()
        if not value:
            raise forms.ValidationError("Please enter your store or business name.")
        return value

    def clean_phone(self):
        return (self.cleaned_data.get("phone") or "").strip()

    def clean_preferred_date(self):
        chosen = self.cleaned_data.get("preferred_date")
        if chosen and chosen < timezone.localdate():
            raise forms.ValidationError("Please choose today or a future date.")
        return chosen
