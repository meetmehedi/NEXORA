"""Admin configuration for Team Members."""

from django.contrib import admin

from apps.core.admin_mixins import BaseUnfoldAdmin
from apps.team.models import TeamMember


@admin.register(TeamMember)
class TeamMemberAdmin(BaseUnfoldAdmin):
    thumbnail_field = "photo"
    list_display = [
        "thumbnail_preview",
        "name",
        "role",
        "division",
        "is_founder",
        "order",
        "is_published",
    ]
    list_display_links = ["thumbnail_preview", "name"]
    list_filter = ["is_founder", "division", "is_published"]
    list_editable = ["is_founder", "order", "is_published"]
    search_fields = ["name", "role", "bio", "email"]
    ordering = ["-is_founder", "order", "name"]
    readonly_fields = ["image_detail_preview", "created_at", "updated_at"]
    fieldsets = (
        ("Profile", {
            "fields": ("name", "role", "division", "is_founder", "bio", "photo", "image_detail_preview"),
        }),
        ("Links", {
            "fields": ("email", "linkedin_url", "github_url", "scholar_url"),
        }),
        ("Publishing", {
            "fields": ("order", "is_published", "created_at", "updated_at"),
        }),
    )
