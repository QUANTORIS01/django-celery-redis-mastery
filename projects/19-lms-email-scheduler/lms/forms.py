"""Forms for the LMS dashboards."""

from django import forms

from .models import EmailReminder


class ReminderForm(forms.ModelForm):
    """Teacher form to schedule a reminder for one of their lessons."""

    class Meta:
        model = EmailReminder
        fields = ["name", "send_at", "subject", "body_template"]
        widgets = {
            "send_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "body_template": forms.Textarea(attrs={"rows": 6}),
        }
