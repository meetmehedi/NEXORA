"""Admin configuration for Services."""

from django.contrib import admin

from apps.core.admin_mixins import BaseUnfoldAdmin
from apps.services.models import Service


@admin.register(Service)
class ServiceAdmin(BaseUnfoldAdmin):
    list_display = ["title", "division", "icon", "order", "is_published", "updated_at"]
    list_filter = ["division", "is_published"]
    list_editable = ["order", "is_published"]
    search_fields = ["title", "summary", "details"]
    prepopulated_fields = {"slug": ("title",)}
    ordering = ["division__order", "order", "title"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        ("Service Details", {
            "fields": ("division", "title", "slug", "icon", "summary", "details"),
        }),
        ("Publishing", {
            "fields": ("order", "is_published", "created_at", "updated_at"),
        }),
    )
