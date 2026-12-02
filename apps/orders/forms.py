from django import forms
from django.utils.translation import gettext_lazy as _

from apps.accounts.forms import PhoneField
from apps.core.models import City

from .models import PaymentMethod


class CheckoutForm(forms.Form):
    first_name = forms.CharField(label=_("First name"), max_length=80,
                                 widget=forms.TextInput(attrs={"autocomplete": "given-name"}))
    last_name = forms.CharField(label=_("Last name"), max_length=80,
                                widget=forms.TextInput(attrs={"autocomplete": "family-name"}))
    phone = PhoneField(label=_("Phone"))
    city = forms.ModelChoiceField(label=_("City"), queryset=City.objects.none(), empty_label=_("Choose a city"))
    district = forms.CharField(label=_("District / microdistrict"), max_length=100, required=False)
    address = forms.CharField(label=_("Street, house"), max_length=200,
                              widget=forms.TextInput(attrs={"placeholder": _("e.g. Rudaki Ave, 45"),
                                                            "autocomplete": "street-address"}))
    apartment = forms.CharField(label=_("Apartment / office"), max_length=50, required=False)
    landmark = forms.CharField(label=_("Landmark"), max_length=200, required=False,
                               widget=forms.TextInput(attrs={"placeholder": _("e.g. near the Sadbarg shopping center")}))
    comment = forms.CharField(label=_("Comment for the order"), required=False, max_length=1000,
                              widget=forms.Textarea(attrs={"rows": 3}))
    payment_method = forms.ChoiceField(label=_("Payment method"), choices=PaymentMethod.choices,
                                       widget=forms.RadioSelect, initial=PaymentMethod.BANK_TRANSFER)
    save_address = forms.BooleanField(label=_("Save this address to my account"), required=False, initial=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["city"].queryset = City.objects.filter(is_active=True)
