"""ContactMessage inbox model."""

from django.db import models

from apps.core.models import TimeStampedModel


class ContactMessage(TimeStampedModel):
    """Inbound inquiry submitted from the public contact form."""

    class Subject(models.TextChoices):
        PROJECT = "project", "Project inquiry"
        RESEARCH = "research", "Research collaboration"
        SECURITY = "security", "Security"
        PARTNERSHIP = "partnership", "Partnership"
        CAREERS = "careers", "Careers"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        NEW = "new", "New"
        READ = "read", "Read"
        REPLIED = "replied", "Replied"
        SPAM = "spam", "Spam"

    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    subject = models.CharField(
        max_length=30,
        choices=Subject.choices,
        default=Subject.PROJECT,
        db_index=True,
    )
    message = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"

    def __str__(self) -> str:
        return f"{self.name} — {self.get_subject_display()} ({self.get_status_display()})"
