"""Careers and JobOpening models."""

from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field

from apps.core.models import OrderedModel, PublishableModel, TimeStampedModel


class JobOpening(TimeStampedModel, PublishableModel, OrderedModel):
    """Open role or fellowship opportunity at NEXORA."""

    class JobType(models.TextChoices):
        FULL_TIME = "full_time", "Full-time"
        PART_TIME = "part_time", "Part-time"
        INTERNSHIP = "internship", "Internship"
        VOLUNTEER = "volunteer", "Volunteer"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    department = models.CharField(max_length=120)
    job_type = models.CharField(
        max_length=20,
        choices=JobType.choices,
        default=JobType.INTERNSHIP,
        db_index=True,
    )
    location = models.CharField(max_length=150, default="Dhaka / Remote (Bangladesh)")
    description = CKEditor5Field("Role Description", config_name="extends")
    requirements = CKEditor5Field("Requirements", config_name="default")
    apply_email = models.EmailField(blank=True)
    apply_url = models.URLField(blank=True)
    is_open = models.BooleanField(default=True, db_index=True)
    deadline = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-is_open", "order", "-created_at"]
        verbose_name = "Job Opening"
        verbose_name_plural = "Job Openings"

    def __str__(self) -> str:
        return f"{self.title} ({self.get_job_type_display()})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("careers:detail", kwargs={"slug": self.slug})
