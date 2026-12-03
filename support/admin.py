from django import forms
from django.contrib import admin

from .models import Ticket, TicketReply
from .sanitizer import sanitize_rich_html


class TicketAdminForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = "__all__"
        widgets = {
            "description": forms.Textarea(
                attrs={
                    "rows": 8,
                    "data-msword-editor": "1",
                    "data-msword-title": "Support Ticket Document",
                }
            )
        }

    def clean_description(self):
        return sanitize_rich_html(self.cleaned_data.get("description", ""))


class TicketReplyAdminForm(forms.ModelForm):
    class Meta:
        model = TicketReply
        fields = ("user", "message", "attachment")
        widgets = {
            "message": forms.Textarea(
                attrs={
                    "rows": 5,
                    "data-msword-editor": "1",
                    "data-msword-compact": "1",
                    "data-msword-title": "Admin Reply Document",
                }
            )
        }

    def clean_message(self):
        return sanitize_rich_html(self.cleaned_data.get("message", ""))


class TicketReplyInline(admin.StackedInline):
    model = TicketReply
    form = TicketReplyAdminForm
    extra = 1
    fields = ("user", "message", "attachment")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    form = TicketAdminForm
    list_display = ("ticket_number", "subject", "user", "category", "priority", "status", "created_at")
    list_editable = ("status", "priority")
    list_filter = ("status", "priority", "category", "created_at")
    search_fields = ("ticket_number", "subject", "user__username", "user__email")
    readonly_fields = ("ticket_number", "created_at", "updated_at")
    inlines = [TicketReplyInline]

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for inst in instances:
            if isinstance(inst, TicketReply):
                if not getattr(inst, "store_id", None) and getattr(form.instance, "store_id", None):
                    inst.store_id = form.instance.store_id
                if not getattr(inst, "user_id", None):
                    inst.user = request.user
            inst.save()
        formset.save_m2m()

    class Media:
        css = {"all": ("css/msword-editor.css?v=20261130-2",)}
        js = ("js/msword-editor.js?v=20261130-2",)


@admin.register(TicketReply)
class TicketReplyAdmin(admin.ModelAdmin):
    form = TicketReplyAdminForm
    list_display = ("ticket", "user", "created_at")
    search_fields = ("ticket__ticket_number", "user__username", "message")

    class Media:
        css = {"all": ("css/msword-editor.css?v=20261130-2",)}
        js = ("js/msword-editor.js?v=20261130-2",)
