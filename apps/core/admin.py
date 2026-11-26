"""Admin configuration for core models, site settings, and user/group RBAC."""

from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from apps.core.admin_mixins import BaseUnfoldAdmin, HistoryUnfoldAdmin, export_queryset_as_csv
from apps.core.models import FAQ, NewsletterSubscriber, Partner, SiteSettings, Tag, Value

# Re-register auth models with Unfold forms & styling
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm
    list_display = ["username", "email", "first_name", "last_name", "is_staff", "is_active"]
    list_filter = ["is_staff", "is_superuser", "is_active", "groups"]
    search_fields = ["username", "email", "first_name", "last_name"]


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]


@admin.register(SiteSettings)
class SiteSettingsAdmin(HistoryUnfoldAdmin):
    thumbnail_field = "logo"
    list_display = ["company_name", "tagline", "contact_email", "updated_at"]
    readonly_fields = [
        "created_at",
        "updated_at",
        "logo_preview",
        "favicon_preview",
        "og_image_preview",
    ]
    fieldsets = (
        ("Brand Identity", {
            "fields": ("company_name", "tagline", "logo", "logo_preview", "favicon", "favicon_preview"),
        }),
        ("Mission & Vision", {
            "fields": ("mission", "vision"),
        }),
        ("Contact & Location", {
            "fields": ("contact_email", "phone", "address"),
        }),
        ("Social Links", {
            "fields": ("linkedin_url", "github_url", "facebook_url", "x_url", "youtube_url"),
        }),
        ("Footer & SEO Defaults", {
            "fields": (
                "footer_text",
                "default_seo_title",
                "default_seo_description",
                "default_og_image",
                "og_image_preview",
                "google_analytics_id",
            ),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
        }),
    )

    def logo_preview(self, obj) -> str:
        if obj.logo:
            return format_html(
                '<img src="{}" style="max-height:64px;border-radius:8px;" alt="Logo" />',
                obj.logo.url,
            )
        return "Using default NEXORA SVG wordmark."

    logo_preview.short_description = "Logo Preview"

    def favicon_preview(self, obj) -> str:
        if obj.favicon:
            return format_html('<img src="{}" style="height:32px;width:32px;" alt="Favicon" />', obj.favicon.url)
        return "Using default SVG favicon."

    favicon_preview.short_description = "Favicon Preview"

    def og_image_preview(self, obj) -> str:
        if obj.default_og_image:
            return format_html(
                '<img src="{}" style="max-width:280px;border-radius:10px;" alt="OG Image" />',
                obj.default_og_image.url,
            )
        return "Using default SVG OpenGraph image."

    og_image_preview.short_description = "Default OG Preview"

    def has_add_permission(self, request) -> bool:
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None) -> bool:
        return False

    def changelist_view(self, request, extra_context=None):
        solo = SiteSettings.get_solo()
        url = reverse("admin:core_sitesettings_change", args=[solo.pk])
        return redirect(url)


@admin.register(Value)
class ValueAdmin(BaseUnfoldAdmin):
    list_display = ["title", "icon", "order", "is_published", "updated_at"]
    list_filter = ["is_published"]
    list_editable = ["order", "is_published"]
    search_fields = ["title", "description"]
    ordering = ["order", "id"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (None, {"fields": ("title", "description", "icon")}),
        ("Publishing", {"fields": ("order", "is_published", "created_at", "updated_at")}),
    )


@admin.register(Partner)
class PartnerAdmin(BaseUnfoldAdmin):
    thumbnail_field = "logo"
    list_display = ["thumbnail_preview", "name", "website_url", "order", "is_published"]
    list_display_links = ["thumbnail_preview", "name"]
    list_filter = ["is_published"]
    list_editable = ["order", "is_published"]
    search_fields = ["name", "website_url"]
    ordering = ["order", "name"]
    readonly_fields = ["image_detail_preview", "created_at", "updated_at"]
    fieldsets = (
        (None, {"fields": ("name", "logo", "image_detail_preview", "website_url")}),
        ("Publishing", {"fields": ("order", "is_published", "created_at", "updated_at")}),
    )


@admin.register(FAQ)
class FAQAdmin(BaseUnfoldAdmin):
    list_display = ["question", "category", "order", "is_published"]
    list_filter = ["category", "is_published"]
    list_editable = ["order", "is_published"]
    search_fields = ["question", "answer", "category"]
    ordering = ["order", "id"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (None, {"fields": ("question", "answer", "category")}),
        ("Publishing", {"fields": ("order", "is_published", "created_at", "updated_at")}),
    )


@admin.register(Tag)
class TagAdmin(BaseUnfoldAdmin):
    list_display = ["name", "slug", "created_at"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    ordering = ["name"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (None, {"fields": ("name", "slug")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(BaseUnfoldAdmin):
    list_display = ["email", "is_confirmed", "subscribed_at"]
    list_filter = ["is_confirmed", "subscribed_at"]
    list_editable = ["is_confirmed"]
    search_fields = ["email"]
    ordering = ["-subscribed_at"]
    readonly_fields = ["subscribed_at"]
    actions = ["export_as_csv"]
    fieldsets = (
        (None, {"fields": ("email", "is_confirmed", "subscribed_at")}),
    )

    @admin.action(description="Export selected subscribers to CSV")
    def export_as_csv(self, request, queryset):
        rows = (
            [sub.email, "Yes" if sub.is_confirmed else "No", sub.subscribed_at.isoformat()]
            for sub in queryset
        )
        return export_queryset_as_csv(
            "nexora-newsletter-subscribers.csv",
            ["Email", "Confirmed", "Subscribed At"],
            rows,
        )
