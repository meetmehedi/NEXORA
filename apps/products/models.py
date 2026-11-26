"""Product models and screenshot galleries for NEXORA's own products."""

from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field
from simple_history.models import HistoricalRecords

from apps.core.image_utils import optimize_image_field
from apps.core.models import OrderedModel, PublishableModel, TimeStampedModel
from apps.core.validators import validate_image_file
from apps.divisions.models import Division


class Product(TimeStampedModel, PublishableModel, OrderedModel):
    """In-house software, research, or venture product built by NEXORA."""

    class Status(models.TextChoices):
        IDEA = "idea", "Idea"
        IN_DEVELOPMENT = "development", "In development"
        BETA = "beta", "Beta"
        LIVE = "live", "Live"

    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    tagline = models.CharField(max_length=240)
    description = CKEditor5Field("Product Description", config_name="extends")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IN_DEVELOPMENT,
        db_index=True,
    )
    division = models.ForeignKey(
        Division,
        on_delete=models.PROTECT,
        related_name="products",
    )
    website_url = models.URLField(blank=True)
    cover_image = models.ImageField(
        upload_to="products/covers/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    is_featured = models.BooleanField(default=False, db_index=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ["order", "-is_featured", "name"]
        verbose_name = "Product"
        verbose_name_plural = "Products"

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        optimize_image_field(self.cover_image, max_size=(1600, 1000))
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("products:detail", kwargs={"slug": self.slug})


class ProductScreenshot(TimeStampedModel, OrderedModel):
    """Screenshot gallery item for a Product."""

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="screenshots",
    )
    image = models.ImageField(
        upload_to="products/screenshots/",
        validators=[validate_image_file],
    )
    caption = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Product Screenshot"
        verbose_name_plural = "Product Screenshots"

    def __str__(self) -> str:
        return self.caption or f"Screenshot #{self.pk}"

    def save(self, *args, **kwargs):
        optimize_image_field(self.image, max_size=(1600, 1000))
        super().save(*args, **kwargs)
