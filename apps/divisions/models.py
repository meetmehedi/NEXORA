"""Division models for NEXORA's core operating pillars."""

from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field

from apps.core.image_utils import optimize_image_field
from apps.core.models import OrderedModel, PublishableModel, TimeStampedModel
from apps.core.validators import validate_image_file


class Division(TimeStampedModel, PublishableModel, OrderedModel):
    """Operating division of NEXORA (Labs, Systems, Secure, Ventures)."""

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    short_description = models.CharField(max_length=280)
    long_description = CKEditor5Field("Detailed Description", config_name="extends")
    icon = models.CharField(
        max_length=60,
        default="cpu",
        help_text="Icon identifier: microscope, cpu, shield, rocket",
    )
    cover_image = models.ImageField(
        upload_to="divisions/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    accent_color = models.CharField(
        max_length=7,
        default="#6366F1",
        help_text="Hex color used for division aura accents (e.g. #818CF8).",
    )

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Division"
        verbose_name_plural = "Divisions"

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        optimize_image_field(self.cover_image, max_size=(1600, 1000))
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("divisions:detail", kwargs={"slug": self.slug})
