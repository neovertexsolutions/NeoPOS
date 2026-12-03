from django import forms
from .models import Ticket, TicketReply
from .sanitizer import sanitize_rich_html, strip_rich_text


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['subject', 'category', 'priority', 'description', 'attachment']
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Briefly summarize your request or issue...'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 8,
                    'data-msword-editor': '1',
                    'data-msword-title': 'New Support Ticket',
                    'placeholder': 'Write your support request in detail (use the Word ribbon above to format text, lists, and highlights)...',
                }
            ),
            'attachment': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def clean_description(self):
        cleaned = sanitize_rich_html(self.cleaned_data.get('description', ''))
        if not strip_rich_text(cleaned):
            raise forms.ValidationError('Please enter a ticket description.')
        return cleaned


class TicketReplyForm(forms.ModelForm):
    class Meta:
        model = TicketReply
        fields = ['message', 'attachment']
        widgets = {
            'message': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 5,
                    'data-msword-editor': '1',
                    'data-msword-compact': '1',
                    'data-msword-title': 'Ticket Reply',
                    'placeholder': 'Write your reply here...',
                }
            ),
            'attachment': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def clean_message(self):
        cleaned = sanitize_rich_html(self.cleaned_data.get('message', ''))
        if not strip_rich_text(cleaned):
            raise forms.ValidationError('Please enter a reply message.')
        return cleaned
