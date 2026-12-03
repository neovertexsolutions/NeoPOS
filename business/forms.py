from decimal import Decimal

from django import forms
from django.core.files.uploadedfile import UploadedFile

from .models import BusinessProfile

MAX_IMAGE_BYTES = 1 * 1024 * 1024  # 1 MB


def _check_image(f, label):
    if isinstance(f, UploadedFile):
        if f.size > MAX_IMAGE_BYTES:
            raise forms.ValidationError(f"{label} must be smaller than 1 MB.")
    return f


class BusinessProfileForm(forms.ModelForm):
    remove_logo = forms.BooleanField(required=False, label="Remove current logo")
    remove_payment_qr = forms.BooleanField(required=False, label="Remove current QR")

    class Meta:
        model = BusinessProfile
        exclude = ("store", "is_setup_complete", "created_at", "updated_at")
        widgets = {
            "logo": forms.FileInput(attrs={"accept": "image/*"}),
            "payment_qr": forms.FileInput(attrs={"accept": "image/*"}),
            "opening_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "closing_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "address_line": forms.TextInput(attrs={"placeholder": "Street, area, landmark"}),
            "phone": forms.TextInput(attrs={"placeholder": "+977 98XXXXXXXX"}),
            "website": forms.TextInput(attrs={"placeholder": "www.example.com"}),
            "tagline": forms.TextInput(attrs={"placeholder": "e.g. Authentic momo since 2015"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = "bs-check"
            elif isinstance(widget, forms.FileInput):
                widget.attrs["class"] = "bs-file"
            else:
                widget.attrs["class"] = "bs-input"

    def clean_logo(self):
        return _check_image(self.cleaned_data.get("logo"), "Logo")

    def clean_payment_qr(self):
        return _check_image(self.cleaned_data.get("payment_qr"), "QR image")

    def clean(self):
        cleaned = super().clean()
        # No tax ID means no tax can be charged on bills.
        if not cleaned.get("is_tax_registered"):
            cleaned["tax_rate"] = Decimal("0")
        for key in ("restaurant_name", "address_line", "city", "phone"):
            if isinstance(cleaned.get(key), str):
                cleaned[key] = cleaned[key].strip()
        return cleaned

    def save(self, commit=True):
        obj = super().save(commit=False)
        if self.cleaned_data.get("remove_logo") and not self.files.get("logo"):
            obj.logo.delete(save=False)
            obj.logo = None
        if self.cleaned_data.get("remove_payment_qr") and not self.files.get("payment_qr"):
            obj.payment_qr.delete(save=False)
            obj.payment_qr = None
        if commit:
            obj.save()
        return obj
