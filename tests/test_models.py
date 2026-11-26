"""Model, singleton, audit history, and validator tests."""

from io import BytesIO

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from apps.core.models import SiteSettings, Tag
from apps.core.validators import validate_image_file, validate_pdf_file
from apps.divisions.models import Division
from apps.insights.models import Category, Insight
from apps.products.models import Product
from apps.projects.models import Project
from apps.research.models import Publication


@pytest.mark.django_db
def test_site_settings_singleton():
    s1 = SiteSettings.get_solo()
    s2 = SiteSettings.get_solo()
    assert s1.pk == 1
    assert s2.pk == 1
    s1.tagline = "Updated Tagline"
    s1.save()
    assert SiteSettings.get_solo().tagline == "Updated Tagline"
    # Singleton delete is a no-op
    s1.delete()
    assert SiteSettings.objects.filter(pk=1).exists()


@pytest.mark.django_db
def test_audit_history_recorded_on_key_models():
    settings_obj = SiteSettings.get_solo()
    assert settings_obj.history.count() >= 1

    div = Division.objects.create(name="NEXORA Labs", short_description="R&D")
    assert div.slug == "nexora-labs"

    prod = Product.objects.create(name="Test Tool", tagline="Fast", description="<p>Desc</p>", division=div)
    assert prod.history.count() == 1
    prod.tagline = "Faster"
    prod.save()
    assert prod.history.count() == 2

    proj = Project.objects.create(title="Audit Case", division=div, problem="<p>P</p>", solution="<p>S</p>", results="<p>R</p>")
    assert proj.history.count() == 1

    pub = Publication.objects.create(title="Paper 1", authors="Team", year=2026)
    assert pub.history.count() == 1

    cat = Category.objects.create(name="Systems")
    ins = Insight.objects.create(title="Note 1", excerpt="Short", body="<p>Body</p>", category=cat)
    assert ins.history.count() == 1
    assert ins.reading_time_minutes >= 1


def test_file_validators():
    # Valid PNG
    buf = BytesIO()
    Image.new("RGB", (20, 20), color="indigo").save(buf, format="PNG")
    valid_png = SimpleUploadedFile("test.png", buf.getvalue(), content_type="image/png")
    validate_image_file(valid_png)

    # Invalid extension
    bad_ext = SimpleUploadedFile("script.exe", b"MZ", content_type="application/octet-stream")
    with pytest.raises(ValidationError):
        validate_image_file(bad_ext)

    # Valid PDF vs fake PDF
    valid_pdf = SimpleUploadedFile("paper.pdf", b"%PDF-1.4\n...", content_type="application/pdf")
    validate_pdf_file(valid_pdf)

    fake_pdf = SimpleUploadedFile("fake.pdf", b"NOTAPDF", content_type="application/pdf")
    with pytest.raises(ValidationError):
        validate_pdf_file(fake_pdf)


@pytest.mark.django_db
def test_tag_slug_auto_generated():
    tag = Tag.objects.create(name="Machine Learning")
    assert tag.slug == "machine-learning"
