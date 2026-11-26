"""Project and Case Study models."""

from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field
from simple_history.models import HistoricalRecords

from apps.core.image_utils import optimize_image_field
from apps.core.models import OrderedModel, PublishableModel, Tag, TimeStampedModel
from apps.core.validators import validate_image_file
from apps.divisions.models import Division


class Project(TimeStampedModel, PublishableModel, OrderedModel):
    """Engineering, research, or security case study."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    client_name = models.CharField(
        max_length=150,
        blank=True,
        help_text="Optional. Leave blank for internal or confidential engagements.",
    )
    division = models.ForeignKey(
        Division,
        on_delete=models.PROTECT,
        related_name="projects",
    )
    problem = CKEditor5Field("Problem Statement", config_name="default")
    solution = CKEditor5Field("Engineering / Research Solution", config_name="extends")
    results = CKEditor5Field("Outcomes & Results", config_name="default")
    tech_stack = models.ManyToManyField(Tag, blank=True, related_name="projects")
    cover_image = models.ImageField(
        upload_to="projects/covers/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    is_featured = models.BooleanField(default=False, db_index=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ["order", "-is_featured", "-created_at"]
        verbose_name = "Project / Case Study"
        verbose_name_plural = "Projects & Case Studies"

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        optimize_image_field(self.cover_image, max_size=(1600, 1000))
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("projects:detail", kwargs={"slug": self.slug})


class ProjectImage(TimeStampedModel, OrderedModel):
    """Gallery image for a Project / CaseStudy."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="gallery",
    )
    image = models.ImageField(
        upload_to="projects/gallery/",
        validators=[validate_image_file],
    )
    caption = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Project Image"
        verbose_name_plural = "Project Gallery"

    def __str__(self) -> str:
        return self.caption or f"Gallery image #{self.pk}"

    def save(self, *args, **kwargs):
        optimize_image_field(self.image, max_size=(1600, 1000))
        super().save(*args, **kwargs)
