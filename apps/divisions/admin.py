"""Admin configuration for Divisions."""

from django.contrib import admin
from django.utils.html import format_html

from apps.core.admin_mixins import BaseUnfoldAdmin
from apps.divisions.models import Division


@admin.register(Division)
class DivisionAdmin(BaseUnfoldAdmin):
    thumbnail_field = "cover_image"
    list_display = [
        "thumbnail_preview",
        "name",
        "accent_badge",
        "icon",
        "order",
        "is_published",
        "updated_at",
    ]
    list_display_links = ["thumbnail_preview", "name"]
    list_filter = ["is_published"]
    list_editable = ["order", "is_published"]
    search_fields = ["name", "short_description", "long_description"]
    prepopulated_fields = {"slug": ("name",)}
    ordering = ["order", "name"]
    readonly_fields = ["image_detail_preview", "created_at", "updated_at"]
    fieldsets = (
        ("Division Identity", {
            "fields": ("name", "slug", "short_description", "long_description"),
        }),
        ("Visual Styling", {
            "fields": ("icon", "accent_color", "cover_image", "image_detail_preview"),
        }),
        ("Publishing", {
            "fields": ("order", "is_published", "created_at", "updated_at"),
        }),
    )

    def accent_badge(self, obj) -> str:
        return format_html(
            '<span style="display:inline-flex;align-items:center;gap:6px;">'
            '<span style="width:12px;height:12px;border-radius:9999px;background:{};display:inline-block;"></span>'
            '<code>{}</code></span>',
            obj.accent_color,
            obj.accent_color,
        )

    accent_badge.short_description = "Accent"
