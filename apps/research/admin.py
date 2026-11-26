"""Admin configuration for Research Publications."""

from django.contrib import admin

from apps.core.admin_mixins import HistoryUnfoldAdmin
from apps.research.models import Publication


@admin.register(Publication)
class PublicationAdmin(HistoryUnfoldAdmin):
    list_display = [
        "title",
        "authors",
        "venue",
        "year",
        "status",
        "order",
        "is_published",
    ]
    list_filter = ["status", "year", "division", "is_published", "tags"]
    list_editable = ["order", "is_published"]
    search_fields = ["title", "authors", "venue", "abstract"]
    filter_horizontal = ["tags"]
    ordering = ["-year", "order", "title"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        ("Publication Metadata", {
            "fields": ("title", "authors", "venue", "year", "status", "division", "tags"),
        }),
        ("Content & Artifacts", {
            "fields": ("abstract", "doi_url", "pdf_file"),
        }),
        ("Publishing", {
            "fields": ("order", "is_published", "created_at", "updated_at"),
        }),
    )
