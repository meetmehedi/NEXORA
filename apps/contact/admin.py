"""Admin configuration for Contact Messages inbox."""

from django.contrib import admin
from django.utils.html import format_html

from apps.contact.models import ContactMessage
from apps.core.admin_mixins import BaseUnfoldAdmin, export_queryset_as_csv


@admin.register(ContactMessage)
class ContactMessageAdmin(BaseUnfoldAdmin):
    list_display = [
        "status_badge",
        "name",
        "email",
        "subject",
        "created_at",
    ]
    list_display_links = ["status_badge", "name"]
    list_filter = ["status", "subject", "created_at"]
    search_fields = ["name", "email", "phone", "message", "internal_notes"]
    ordering = ["-created_at"]
    readonly_fields = [
        "name",
        "email",
        "phone",
        "subject",
        "message",
        "ip_address",
        "user_agent",
        "created_at",
        "updated_at",
    ]
    actions = ["mark_as_read", "mark_as_replied", "mark_as_spam", "export_as_csv"]
    fieldsets = (
        ("Submitted Message (Read-Only)", {
            "fields": ("name", "email", "phone", "subject", "message"),
        }),
        ("Triage & Internal Notes", {
            "fields": ("status", "internal_notes"),
        }),
        ("Request Metadata", {
            "fields": ("ip_address", "user_agent", "created_at", "updated_at"),
        }),
    )

    def has_add_permission(self, request) -> bool:
        return False

    def status_badge(self, obj) -> str:
        styles = {
            ContactMessage.Status.NEW: ("#f59e0b", "rgba(245,158,11,0.16)", "UNREAD"),
            ContactMessage.Status.READ: ("#38bdf8", "rgba(56,189,248,0.14)", "Read"),
            ContactMessage.Status.REPLIED: ("#34d399", "rgba(52,211,153,0.14)", "Replied"),
            ContactMessage.Status.SPAM: ("#f87171", "rgba(248,113,113,0.14)", "Spam"),
        }
        color, bg, label = styles.get(obj.status, ("#94a3b8", "rgba(148,163,184,0.14)", obj.status))
        return format_html(
            '<span style="display:inline-block;padding:3px 10px;border-radius:9999px;'
            'font-size:11px;font-weight:700;letter-spacing:0.04em;color:{};background:{};border:1px solid {};">{}</span>',
            color,
            bg,
            color,
            label,
        )

    status_badge.short_description = "Status"
    status_badge.admin_order_field = "status"

    @admin.action(description="Mark selected messages as Read")
    def mark_as_read(self, request, queryset):
        updated = queryset.update(status=ContactMessage.Status.READ)
        self.message_user(request, f"{updated} message(s) marked as Read.")

    @admin.action(description="Mark selected messages as Replied")
    def mark_as_replied(self, request, queryset):
        updated = queryset.update(status=ContactMessage.Status.REPLIED)
        self.message_user(request, f"{updated} message(s) marked as Replied.")

    @admin.action(description="Mark selected messages as Spam")
    def mark_as_spam(self, request, queryset):
        updated = queryset.update(status=ContactMessage.Status.SPAM)
        self.message_user(request, f"{updated} message(s) marked as Spam.")

    @admin.action(description="Export selected messages to CSV")
    def export_as_csv(self, request, queryset):
        rows = (
            [
                msg.id,
                msg.get_status_display(),
                msg.name,
                msg.email,
                msg.phone,
                msg.get_subject_display(),
                msg.message,
                msg.internal_notes,
                msg.ip_address or "",
                msg.created_at.isoformat(),
            ]
            for msg in queryset
        )
        return export_queryset_as_csv(
            "nexora-contact-messages.csv",
            ["ID", "Status", "Name", "Email", "Phone", "Subject", "Message", "Internal Notes", "IP", "Created At"],
            rows,
        )
