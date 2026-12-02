from django.contrib import admin

from .models import Brand, Category, Favorite, Product, ProductImage, ProductSpecification, Review


class ImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class SpecInline(admin.TabularInline):
    model = ProductSpecification
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name_ru", "name_tg", "kind", "group", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    prepopulated_fields = {"slug": ("name_en",)}


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "country")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "brand", "price", "old_price", "stock", "is_active", "is_featured")
    list_editable = ("price", "stock", "is_active")
    list_filter = ("category", "brand", "is_active", "is_featured", "is_new")
    search_fields = ("name", "sku")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ImageInline, SpecInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "is_approved", "created_at")
    list_filter = ("is_approved", "rating")


admin.site.register(Favorite)
