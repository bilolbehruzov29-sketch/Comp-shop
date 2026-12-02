from django import forms
from django.contrib.auth import get_user_model
from django.forms import inlineformset_factory
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Category, Product, ProductImage, ProductSpecification
from apps.core import roles
from apps.core.models import City
from apps.orders.models import Delivery
from apps.payments.models import BankAccount

User = get_user_model()


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "name", "slug", "sku", "category", "brand", "price", "old_price", "stock", "warranty_months",
            "is_active", "is_featured", "is_new",
            "short_description_tg", "short_description_ru", "short_description_en",
            "description_tg", "description_ru", "description_en",
            "power_draw", "compat", "accent_color", "model_3d",
        ]
        widgets = {
            "description_tg": forms.Textarea(attrs={"rows": 4}),
            "description_ru": forms.Textarea(attrs={"rows": 4}),
            "description_en": forms.Textarea(attrs={"rows": 4}),
            "compat": forms.Textarea(attrs={"rows": 4, "class": "font-monospace"}),
            "accent_color": forms.TextInput(attrs={"type": "color"}),
        }


ImageFormSet = inlineformset_factory(Product, ProductImage, fields=["image", "alt", "sort_order"], extra=1,
                                     can_delete=True)
SpecFormSet = inlineformset_factory(
    Product, ProductSpecification, fields=["name_tg", "name_ru", "name_en", "value_tg", "value_ru", "value_en",
                                           "sort_order"], extra=2, can_delete=True)


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["slug", "kind", "group", "name_tg", "name_ru", "name_en", "description_tg", "description_ru",
                  "description_en", "icon", "sort_order", "is_active"]
        widgets = {f"description_{c}": forms.Textarea(attrs={"rows": 2}) for c in ("tg", "ru", "en")}


class BankAccountForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = ["bank_name", "recipient", "card_number", "account_number", "phone", "instructions_tg",
                  "instructions_ru", "instructions_en", "is_active", "sort_order"]
        widgets = {f"instructions_{c}": forms.Textarea(attrs={"rows": 3}) for c in ("tg", "ru", "en")}


class CityForm(forms.ModelForm):
    class Meta:
        model = City
        fields = ["name_tg", "name_ru", "name_en", "region", "delivery_cost", "delivery_days", "is_active",
                  "sort_order"]


class StatusForm(forms.Form):
    status = forms.ChoiceField(label=_("New status"))
    comment = forms.CharField(label=_("Comment"), required=False, max_length=500)

    def __init__(self, *args, choices=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = choices


class DeliveryForm(forms.ModelForm):
    class Meta:
        model = Delivery
        fields = ["courier", "scheduled_date", "notes"]
        widgets = {"scheduled_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["courier"].queryset = User.objects.filter(
            groups__name=roles.GROUP_NAMES[roles.COURIER], is_active=True).distinct()


class UserRoleForm(forms.Form):
    ROLE_CHOICES = [("", _("Customer")), (roles.MANAGER, _("Manager")), (roles.COURIER, _("Courier")),
                    (roles.ADMIN, _("Administrator"))]
    role = forms.ChoiceField(label=_("Role"), choices=ROLE_CHOICES, required=False)
