from django import forms
from django.utils.translation import gettext_lazy as _

from apps.core.validators import validate_receipt_file


class ReceiptUploadForm(forms.Form):
    file = forms.FileField(label=_("Photo or screenshot of the receipt"), validators=[validate_receipt_file],
                           widget=forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp,application/pdf"}))
    note = forms.CharField(label=_("Note (optional)"), max_length=300, required=False,
                           widget=forms.TextInput(attrs={"placeholder": _("e.g. paid from a card ending in 1234")}))


class ReviewDecisionForm(forms.Form):
    comment = forms.CharField(label=_("Comment"), max_length=500, required=False,
                              widget=forms.Textarea(attrs={"rows": 2}))
