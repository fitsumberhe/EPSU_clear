from django import forms
from clearances.models import OfficeCheck


class StudentIdLookupForm(forms.Form):
    student_id = forms.CharField(
        max_length=30,
        label="Student ID",
        widget=forms.TextInput(attrs={"placeholder": "e.g. EPSU2500544"}),
    )


class OfficeDecisionForm(forms.Form):
    decision = forms.ChoiceField(
        choices=[
            (OfficeCheck.Decision.APPROVED, "Approve"),
            (OfficeCheck.Decision.REJECTED, "Reject"),
        ]
    )
    note = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 2, "placeholder": "Required when rejecting"}),
    )

    def clean(self):
        cleaned = super().clean()
        decision = cleaned.get("decision")
        note = (cleaned.get("note") or "").strip()
        if decision == OfficeCheck.Decision.REJECTED and not note:
            raise forms.ValidationError("A rejection note is required when rejecting a clearance.")
        cleaned["note"] = note
        return cleaned
