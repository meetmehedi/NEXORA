"""Service models representing client offerings per division."""

from django.db import models
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field

from apps.core.models import OrderedModel, PublishableModel, TimeStampedModel
from apps.divisions.models import Division


class Service(TimeStampedModel, PublishableModel, OrderedModel):
    """Client service offering under a NEXORA division."""

    division = models.ForeignKey(
        Division,
        on_delete=models.CASCADE,
        related_name="services",
    )
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    summary = models.TextField(max_length=350)
    details = CKEditor5Field("Service Details", config_name="default", blank=True)
    icon = models.CharField(
        max_length=60,
        default="layers",
        help_text="Icon identifier: layers, code, shield, database, flask, rocket",
    )

    class Meta:
        ordering = ["division__order", "order", "title"]
        verbose_name = "Service"
        verbose_name_plural = "Services"

    def __str__(self) -> str:
        return f"{self.title} ({self.division.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
