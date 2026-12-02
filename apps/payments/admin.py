from django.contrib import admin

from .models import BankAccount, Payment, PaymentReceipt


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ("bank_name", "recipient", "card_number", "is_active", "sort_order")
    list_editable = ("is_active", "sort_order")


class ReceiptInline(admin.TabularInline):
    model = PaymentReceipt
    extra = 0
    readonly_fields = ("file", "uploaded_by", "uploaded_at")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "method", "amount", "status", "reviewed_by", "reviewed_at")
    list_filter = ("method", "status")
    inlines = [ReceiptInline]
