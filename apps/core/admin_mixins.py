"""Shared Django Unfold admin mixins, thumbnail helpers, and CSV exporters."""

import csv
from typing import Iterable

from django.http import HttpResponse
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from simple_history.admin import SimpleHistoryAdmin
from unfold.admin import ModelAdmin


class ThumbnailMixin:
    """Provide safe list and detail image thumbnails in admin."""

    thumbnail_field: str = "cover_image"

    def _get_image_field(self, obj):
        return getattr(obj, self.thumbnail_field, None)

    def thumbnail_preview(self, obj) -> str:
        img = self._get_image_field(obj)
        if img and getattr(img, "url", None):
            return format_html(
                '<img src="{}" alt="" style="width:40px;height:40px;object-fit:cover;border-radius:8px;border:1px solid rgba(148,163,184,0.25);" />',
                img.url,
            )
        return mark_safe(
            '<span style="display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:8px;background:rgba(99,102,241,0.12);color:#818cf8;font-size:11px;font-weight:600;">—</span>'
        )

    thumbnail_preview.short_description = "Image"

    def image_detail_preview(self, obj) -> str:
        img = self._get_image_field(obj)
        if img and getattr(img, "url", None):
            return format_html(
                '<img src="{}" alt="" style="max-width:320px;max-height:200px;object-fit:cover;border-radius:12px;border:1px solid rgba(148,163,184,0.25);" />',
                img.url,
            )
        return "No image uploaded."

    image_detail_preview.short_description = "Current Image Preview"


def export_queryset_as_csv(filename: str, headers: list[str], rows: Iterable[list]) -> HttpResponse:
    """Stream a Django queryset export as a UTF-8 CSV attachment."""
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    writer = csv.writer(response)
    writer.writerow(headers)
    for row in rows:
        writer.writerow(row)
    return response


class BaseUnfoldAdmin(ThumbnailMixin, ModelAdmin):
    """Base Unfold ModelAdmin with thumbnail support."""

    list_per_page = 25


class HistoryUnfoldAdmin(SimpleHistoryAdmin, BaseUnfoldAdmin):
    """Unfold ModelAdmin integrated with django-simple-history audit trails."""

    history_list_display = ["history_date", "history_user", "history_type"]
