from django.contrib import admin

from .models import Delivery, Order, OrderItem, OrderStatusHistory


class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "sku", "unit_price", "quantity", "build_name")


class HistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ("status", "payment_status", "comment", "changed_by", "created_at")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "full_name", "phone", "city", "status", "payment_method", "payment_status", "total",
                    "created_at")
    list_filter = ("status", "payment_method", "payment_status", "city")
    search_fields = ("number", "phone", "last_name", "email")
    readonly_fields = ("number", "subtotal", "delivery_cost", "total")
    inlines = [ItemInline, HistoryInline]


admin.site.register(Delivery)
