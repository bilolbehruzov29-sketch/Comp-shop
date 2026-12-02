from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "kind", "is_read", "sent_email", "sent_sms", "created_at")
    list_filter = ("kind", "is_read")
    search_fields = ("title", "user__email")
