"""Admin configuration for Job Openings."""

from django.contrib import admin

from apps.careers.models import JobOpening
from apps.core.admin_mixins import BaseUnfoldAdmin


@admin.register(JobOpening)
class JobOpeningAdmin(BaseUnfoldAdmin):
    list_display = [
        "title",
        "department",
        "job_type",
        "location",
        "is_open",
        "deadline",
        "order",
        "is_published",
    ]
    list_filter = ["is_open", "job_type", "department", "is_published"]
    list_editable = ["is_open", "order", "is_published"]
    search_fields = ["title", "department", "location", "description", "requirements"]
    prepopulated_fields = {"slug": ("title",)}
    ordering = ["-is_open", "order", "-created_at"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        ("Role Overview", {
            "fields": ("title", "slug", "department", "job_type", "location"),
        }),
        ("Details & Application", {
            "fields": ("description", "requirements", "apply_email", "apply_url", "deadline"),
        }),
        ("Visibility", {
            "fields": ("is_open", "order", "is_published", "created_at", "updated_at"),
        }),
    )
