from django.contrib import admin

from .models import City


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name_ru", "name_tg", "region", "delivery_cost", "delivery_days", "is_active", "sort_order")
    list_editable = ("delivery_cost", "is_active", "sort_order")
    list_filter = ("region", "is_active")
