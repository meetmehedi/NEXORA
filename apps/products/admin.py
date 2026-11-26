"""Admin configuration for Products and Screenshot Galleries."""

from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import TabularInline

from apps.core.admin_mixins import HistoryUnfoldAdmin
from apps.products.models import Product, ProductScreenshot


class ProductScreenshotInline(TabularInline):
    model = ProductScreenshot
    extra = 1
    fields = ["image", "preview", "caption", "order"]
    readonly_fields = ["preview"]

    def preview(self, obj) -> str:
        if obj.image:
            return format_html(
                '<img src="{}" style="width:64px;height:40px;object-fit:cover;border-radius:6px;" alt="" />',
                obj.image.url,
            )
        return "—"

    preview.short_description = "Preview"


@admin.register(Product)
class ProductAdmin(HistoryUnfoldAdmin):
    thumbnail_field = "cover_image"
    list_display = [
        "thumbnail_preview",
        "name",
        "division",
        "status",
        "is_featured",
        "order",
        "is_published",
        "updated_at",
    ]
    list_display_links = ["thumbnail_preview", "name"]
    list_filter = ["status", "division", "is_featured", "is_published"]
    list_editable = ["is_featured", "order", "is_published"]
    search_fields = ["name", "tagline", "description"]
    prepopulated_fields = {"slug": ("name",)}
    ordering = ["order", "-is_featured", "name"]
    readonly_fields = ["image_detail_preview", "created_at", "updated_at"]
    inlines = [ProductScreenshotInline]
    fieldsets = (
        ("Product Identity", {
            "fields": ("name", "slug", "division", "status", "tagline", "description"),
        }),
        ("Media & Links", {
            "fields": ("website_url", "cover_image", "image_detail_preview"),
        }),
        ("Publishing", {
            "fields": ("is_featured", "order", "is_published", "created_at", "updated_at"),
        }),
    )
