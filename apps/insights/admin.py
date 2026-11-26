"""Admin configuration for Insights and Categories."""

from django.contrib import admin

from apps.core.admin_mixins import BaseUnfoldAdmin, HistoryUnfoldAdmin
from apps.insights.models import Category, Insight


@admin.register(Category)
class CategoryAdmin(BaseUnfoldAdmin):
    list_display = ["name", "slug", "order", "updated_at"]
    list_editable = ["order"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}
    ordering = ["order", "name"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (None, {"fields": ("name", "slug", "description", "order")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(Insight)
class InsightAdmin(HistoryUnfoldAdmin):
    thumbnail_field = "cover_image"
    list_display = [
        "thumbnail_preview",
        "title",
        "category",
        "author",
        "published_at",
        "is_published",
    ]
    list_display_links = ["thumbnail_preview", "title"]
    list_filter = ["is_published", "category", "author", "tags", "published_at"]
    list_editable = ["is_published"]
    search_fields = ["title", "excerpt", "body"]
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ["tags"]
    ordering = ["-published_at"]
    readonly_fields = ["image_detail_preview", "created_at", "updated_at"]
    fieldsets = (
        ("Article", {
            "fields": ("title", "slug", "author", "category", "tags", "excerpt", "body"),
        }),
        ("Media", {
            "fields": ("cover_image", "image_detail_preview"),
        }),
        ("SEO & Publishing", {
            "fields": ("seo_title", "seo_description", "published_at", "is_published", "created_at", "updated_at"),
        }),
    )
