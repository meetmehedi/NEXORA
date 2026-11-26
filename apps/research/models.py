"""Research publications model."""

from django.db import models
from simple_history.models import HistoricalRecords

from apps.core.models import OrderedModel, PublishableModel, Tag, TimeStampedModel
from apps.core.validators import validate_pdf_file
from apps.divisions.models import Division


class Publication(TimeStampedModel, PublishableModel, OrderedModel):
    """Academic paper, technical report, or ongoing research publication."""

    class Status(models.TextChoices):
        ACCEPTED = "accepted", "Accepted"
        UNDER_REVIEW = "under_review", "Under review"
        ONGOING = "ongoing", "Ongoing"

    title = models.CharField(max_length=300)
    authors = models.CharField(max_length=400)
    venue = models.CharField(max_length=240, blank=True)
    year = models.PositiveIntegerField(db_index=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ONGOING,
        db_index=True,
    )
    division = models.ForeignKey(
        Division,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="publications",
    )
    doi_url = models.URLField("DOI / External Link", blank=True)
    abstract = models.TextField(blank=True)
    pdf_file = models.FileField(
        "PDF Document",
        upload_to="research/pdfs/",
        blank=True,
        null=True,
        validators=[validate_pdf_file],
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="publications")
    history = HistoricalRecords()

    class Meta:
        ordering = ["-year", "order", "title"]
        verbose_name = "Publication"
        verbose_name_plural = "Publications"

    def __str__(self) -> str:
        return f"{self.title} ({self.year})"
