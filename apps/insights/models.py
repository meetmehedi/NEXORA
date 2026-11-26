"""Insights (blog) category and article models."""

import math
import re

from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field
from simple_history.models import HistoricalRecords

from apps.core.image_utils import optimize_image_field
from apps.core.models import OrderedModel, PublishableModel, Tag, TimeStampedModel
from apps.core.validators import validate_image_file
from apps.team.models import TeamMember


class Category(TimeStampedModel, OrderedModel):
    """Editorial category for Insights."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("insights:category", kwargs={"slug": self.slug})


class Insight(TimeStampedModel, PublishableModel):
    """Article, engineering note, or research highlight."""

    title = models.CharField(max_length=220)
    slug = models.SlugField(max_length=240, unique=True, blank=True)
    author = models.ForeignKey(
        TeamMember,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="insights",
    )
    cover_image = models.ImageField(
        upload_to="insights/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    excerpt = models.TextField(max_length=400)
    body = CKEditor5Field("Article Body", config_name="extends")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="insights",
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="insights")
    published_at = models.DateTimeField(default=timezone.now, db_index=True)
    seo_title = models.CharField(max_length=160, blank=True)
    seo_description = models.TextField(max_length=320, blank=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ["-published_at", "-created_at"]
        verbose_name = "Insight"
        verbose_name_plural = "Insights"

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        optimize_image_field(self.cover_image, max_size=(1600, 1000))
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("insights:detail", kwargs={"slug": self.slug})

    @property
    def reading_time_minutes(self) -> int:
        words = len(re.findall(r"\w+", strip_tags(self.body)))
        return max(1, math.ceil(words / 200))
