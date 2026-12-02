from django.contrib import admin

from .models import PCBuild, PCBuildItem


class ItemInline(admin.TabularInline):
    model = PCBuildItem
    extra = 0


@admin.register(PCBuild)
class PCBuildAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "status", "total_power", "updated_at")
    list_filter = ("status",)
    inlines = [ItemInline]
