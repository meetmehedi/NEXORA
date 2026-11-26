"""Public route tests for both seeded and empty states, plus 404 handling."""

import pytest
from django.urls import reverse

from apps.careers.models import JobOpening
from apps.divisions.models import Division
from apps.insights.models import Category, Insight
from apps.products.models import Product
from apps.projects.models import Project


@pytest.mark.django_db
def test_all_static_public_pages_return_200_when_empty(client):
    routes = [
        reverse("core:home"),
        reverse("core:about"),
        reverse("divisions:list"),
        reverse("services:list"),
        reverse("products:list"),
        reverse("projects:list"),
        reverse("research:list"),
        reverse("team:list"),
        reverse("insights:list"),
        reverse("careers:list"),
        reverse("contact:index"),
        reverse("core:privacy"),
        reverse("core:terms"),
    ]
    for url in routes:
        resp = client.get(url)
        assert resp.status_code == 200, f"Failed on empty DB for {url}"

    # Verify graceful empty state copy on Research
    research_resp = client.get(reverse("research:list"))
    assert b"No publications yet" in research_resp.content


@pytest.mark.django_db
def test_all_public_pages_and_details_return_200_when_seeded(client, seeded_db):
    division = Division.objects.published().first()
    product = Product.objects.published().first()
    project = Project.objects.published().first()
    insight = Insight.objects.published().first()
    category = Category.objects.first()
    job = JobOpening.objects.published().first()

    urls = [
        reverse("core:home"),
        reverse("core:about"),
        reverse("divisions:list"),
        division.get_absolute_url(),
        reverse("services:list"),
        reverse("products:list"),
        product.get_absolute_url(),
        reverse("projects:list"),
        project.get_absolute_url(),
        reverse("research:list"),
        reverse("research:list") + "?year=2026&status=ongoing",
        reverse("team:list"),
        reverse("insights:list"),
        reverse("insights:list") + "?q=NEXORA",
        category.get_absolute_url(),
        insight.get_absolute_url(),
        reverse("careers:list"),
        job.get_absolute_url(),
        reverse("contact:index"),
        reverse("core:privacy"),
        reverse("core:terms"),
    ]
    for url in urls:
        resp = client.get(url)
        assert resp.status_code == 200, f"Failed for {url}"

    # HTMX partial response for research filtering
    hx_resp = client.get(reverse("research:list"), HTTP_HX_REQUEST="true")
    assert hx_resp.status_code == 200
    assert b"<!DOCTYPE html>" not in hx_resp.content


@pytest.mark.django_db
def test_custom_404_page(client):
    resp = client.get("/non-existent-nexora-page/")
    assert resp.status_code == 404
    assert b"Signal lost in the aura" in resp.content
