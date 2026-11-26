"""Team member model."""

from django.db import models

from apps.core.image_utils import optimize_image_field
from apps.core.models import OrderedModel, PublishableModel, TimeStampedModel
from apps.core.validators import validate_image_file
from apps.divisions.models import Division


class TeamMember(TimeStampedModel, PublishableModel, OrderedModel):
    """Founder, researcher, engineer, or advisor at NEXORA."""

    name = models.CharField(max_length=150)
    role = models.CharField(max_length=150)
    bio = models.TextField(blank=True)
    photo = models.ImageField(
        upload_to="team/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    division = models.ForeignKey(
        Division,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="team_members",
    )
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    scholar_url = models.URLField("Google Scholar URL", blank=True)
    email = models.EmailField(blank=True)
    is_founder = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["-is_founder", "order", "name"]
        verbose_name = "Team Member"
        verbose_name_plural = "Team Members"

    def __str__(self) -> str:
        return f"{self.name} — {self.role}"

    def save(self, *args, **kwargs):
        optimize_image_field(self.photo, max_size=(800, 800))
        super().save(*args, **kwargs)

    @property
    def initials(self) -> str:
        parts = [p[0].upper() for p in self.name.split() if p]
        return "".join(parts[:2]) or "NX"
