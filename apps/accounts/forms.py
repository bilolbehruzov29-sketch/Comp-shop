from django import forms
from django.utils.translation import gettext_lazy as _

from apps.core.models import City
from apps.core.validators import normalize_phone, validate_tj_phone

from .models import Address, User, UserProfile


class PhoneField(forms.CharField):
    def __init__(self, **kwargs):
        kwargs.setdefault("max_length", 20)
        kwargs.setdefault("widget", forms.TextInput(attrs={
            "placeholder": "+992 90 123 4567", "inputmode": "tel", "autocomplete": "tel"}))
        super().__init__(**kwargs)

    def clean(self, value):
        value = super().clean(value)
        if not value:
            return value
        validate_tj_phone(value)
        return normalize_phone(value)


class SignupExtraForm(forms.Form):
    """Extra fields for django-allauth signup."""

    first_name = forms.CharField(label=_("First name"), max_length=80,
                                 widget=forms.TextInput(attrs={"autocomplete": "given-name"}))
    last_name = forms.CharField(label=_("Last name"), max_length=80,
                                widget=forms.TextInput(attrs={"autocomplete": "family-name"}))
    phone = PhoneField(label=_("Phone (optional)"), required=False)

    field_order = ["first_name", "last_name", "email", "phone", "password1", "password2"]

    def signup(self, request, user):
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.phone = self.cleaned_data.get("phone") or ""
        user.phone_verified = False
        user.save()


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name"]


class ProfileExtraForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["birth_date"]
        widgets = {"birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}


class SettingsForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["language", "theme", "accent", "notify_email", "notify_sms"]
        widgets = {"language": forms.Select, "theme": forms.RadioSelect, "accent": forms.RadioSelect}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["accent"].required = False

    def clean_accent(self):
        return self.cleaned_data.get("accent") or (self.instance.accent if self.instance.pk else "sand")


class PhoneRequestForm(forms.Form):
    phone = PhoneField(label=_("Phone number"))


class PhoneCodeForm(forms.Form):
    code = forms.CharField(label=_("Code from SMS"), min_length=6, max_length=6, widget=forms.TextInput(attrs={
        "inputmode": "numeric", "autocomplete": "one-time-code", "pattern": "[0-9]{6}", "placeholder": "••••••"}))


class AddressForm(forms.ModelForm):
    phone = PhoneField(label=_("Phone"))

    class Meta:
        model = Address
        fields = ["label", "recipient", "phone", "city", "district", "street", "apartment", "landmark", "is_default"]
        widgets = {"landmark": forms.TextInput(attrs={"placeholder": _("e.g. near the Sadbarg shopping center")})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["city"].queryset = City.objects.filter(is_active=True)
