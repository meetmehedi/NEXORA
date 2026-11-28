"""Core models, abstract mixins, site settings, and taxonomy."""

from django.core.cache import cache
from django.db import models
from django.utils.text import slugify
from simple_history.models import HistoricalRecords

from apps.core.image_utils import optimize_image_field
from apps.core.validators import validate_image_file

SITE_SETTINGS_CACHE_KEY = "nexora_site_settings_solo"


class TimeStampedModel(models.Model):
    """Abstract base providing creation and modification timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class PublishableQuerySet(models.QuerySet):
    """Custom queryset with published filter."""

    def published(self):
        return self.filter(is_published=True)


class PublishableManager(models.Manager):
    """Manager exposing .published() helper."""

    def get_queryset(self):
        return PublishableQuerySet(self.model, using=self._db)

    def published(self):
        return self.get_queryset().published()


class PublishableModel(models.Model):
    """Abstract base adding is_published flag and published() manager."""

    is_published = models.BooleanField(default=True, db_index=True)

    objects = PublishableManager()

    class Meta:
        abstract = True


class OrderedModel(models.Model):
    """Abstract base adding display order."""

    order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        abstract = True


class SiteSettings(TimeStampedModel):
    """Singleton global configuration for NEXORA."""

    company_name = models.CharField(max_length=120, default="NEXORA")
    tagline = models.CharField(max_length=200, default="Building What's Next.")
    logo = models.ImageField(
        upload_to="brand/",
        blank=True,
        null=True,
        validators=[validate_image_file],
        help_text="Optional custom logo replacing the default SVG wordmark.",
    )
    favicon = models.ImageField(
        upload_to="brand/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    mission = models.TextField(
        default=(
            "To empower the next generation of innovators through technology, research "
            "and entrepreneurship, transforming ambitious ideas into solutions that create "
            "meaningful global impact."
        )
    )
    vision = models.TextField(
        default=(
            "To become a globally recognized innovation ecosystem where young minds build "
            "technologies, businesses and solutions that shape the future."
        )
    )
    contact_email = models.EmailField(default="hello@nexora.example")
    phone = models.CharField(max_length=40, blank=True)
    address = models.TextField(blank=True, default="Global Operations (Remote-First)")
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    x_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    footer_text = models.CharField(
        max_length=255,
        default="Global innovation company delivering research, ML, full stack, ETL, DevOps & automation.",
    )
    default_seo_title = models.CharField(
        max_length=160,
        default="NEXORA — Building What's Next.",
    )
    default_seo_description = models.TextField(
        default=(
            "NEXORA is a global innovation company delivering research, ML-integrated projects, "
            "full stack development, web apps, ETL, DevOps, CI/CD, and automation worldwide."
        )
    )
    default_og_image = models.ImageField(
        upload_to="brand/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    google_analytics_id = models.CharField(
        max_length=40,
        blank=True,
        help_text="Optional GA4 Measurement ID (e.g. G-XXXXXXXXXX).",
    )
    history = HistoricalRecords()

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self) -> str:
        return self.company_name

    def save(self, *args, **kwargs):
        self.pk = 1
        optimize_image_field(self.logo, max_size=(800, 800))
        optimize_image_field(self.favicon, max_size=(256, 256))
        optimize_image_field(self.default_og_image, max_size=(1200, 630))
        super().save(*args, **kwargs)
        cache.delete(SITE_SETTINGS_CACHE_KEY)

    def delete(self, *args, **kwargs):
        # Singleton cannot be deleted via normal model calls
        pass

    @classmethod
    def get_solo(cls) -> "SiteSettings":
        obj = cache.get(SITE_SETTINGS_CACHE_KEY)
        if obj is None:
            obj, _ = cls.objects.get_or_create(pk=1)
            cache.set(SITE_SETTINGS_CACHE_KEY, obj, 300)
        return obj


class Value(TimeStampedModel, PublishableModel, OrderedModel):
    """Company core values displayed on Home and About."""

    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(
        max_length=60,
        default="sparkles",
        help_text="Icon identifier: sparkles, users, microscope, rocket, shield",
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Core Value"
        verbose_name_plural = "Core Values"

    def __str__(self) -> str:
        return self.title


class Partner(TimeStampedModel, PublishableModel, OrderedModel):
    """Partners and academic or ecosystem affiliations."""

    name = models.CharField(max_length=150)
    logo = models.ImageField(
        upload_to="partners/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    website_url = models.URLField(blank=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Partner / Affiliation"
        verbose_name_plural = "Partners & Affiliations"

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        optimize_image_field(self.logo, max_size=(600, 300))
        super().save(*args, **kwargs)


class FAQ(TimeStampedModel, PublishableModel, OrderedModel):
    """Frequently asked questions shown on Contact page."""

    question = models.CharField(max_length=255)
    answer = models.TextField()
    category = models.CharField(max_length=80, default="General")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self) -> str:
        return self.question


class Tag(TimeStampedModel):
    """Shared tag taxonomy for Projects, Publications, and Insights."""

    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=70, unique=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class NewsletterSubscriber(models.Model):
    """Newsletter email subscriber."""

    email = models.EmailField(unique=True)
    is_confirmed = models.BooleanField(default=False)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-subscribed_at"]
        verbose_name = "Newsletter Subscriber"
        verbose_name_plural = "Newsletter Subscribers"

    def __str__(self) -> str:
        return self.email
