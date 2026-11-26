"""Admin configuration for Projects & Case Studies."""

from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import TabularInline

from apps.core.admin_mixins import HistoryUnfoldAdmin
from apps.projects.models import Project, ProjectImage


class ProjectImageInline(TabularInline):
    model = ProjectImage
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


@admin.register(Project)
class ProjectAdmin(HistoryUnfoldAdmin):
    thumbnail_field = "cover_image"
    list_display = [
        "thumbnail_preview",
        "title",
        "division",
        "client_name",
        "is_featured",
        "order",
        "is_published",
        "updated_at",
    ]
    list_display_links = ["thumbnail_preview", "title"]
    list_filter = ["division", "is_featured", "is_published", "tech_stack"]
    list_editable = ["is_featured", "order", "is_published"]
    search_fields = ["title", "client_name", "problem", "solution", "results"]
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ["tech_stack"]
    ordering = ["order", "-is_featured", "-created_at"]
    readonly_fields = ["image_detail_preview", "created_at", "updated_at"]
    inlines = [ProjectImageInline]
    fieldsets = (
        ("Case Study Overview", {
            "fields": ("title", "slug", "division", "client_name", "tech_stack"),
        }),
        ("Narrative", {
            "fields": ("problem", "solution", "results"),
        }),
        ("Visuals", {
            "fields": ("cover_image", "image_detail_preview"),
        }),
        ("Publishing", {
            "fields": ("is_featured", "order", "is_published", "created_at", "updated_at"),
        }),
    )
