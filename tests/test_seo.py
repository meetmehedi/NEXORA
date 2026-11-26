"""SEO tests: sitemap.xml, robots.txt, and JSON-LD schema."""

import pytest
from django.urls import reverse

from apps.insights.models import Insight


@pytest.mark.django_db
def test_sitemap_xml_and_robots_txt(client, seeded_db):
    sitemap_resp = client.get("/sitemap.xml")
    assert sitemap_resp.status_code == 200
    assert b"<urlset" in sitemap_resp.content
    assert b"/divisions/nexora-labs/" in sitemap_resp.content

    robots_resp = client.get("/robots.txt")
    assert robots_resp.status_code == 200
    assert b"Sitemap:" in robots_resp.content
    assert b"Disallow: /admin/" in robots_resp.content


@pytest.mark.django_db
def test_json_ld_schemas_rendered(client, seeded_db):
    home_resp = client.get(reverse("core:home"))
    assert b'"@type": "Organization"' in home_resp.content

    insight = Insight.objects.published().first()
    detail_resp = client.get(insight.get_absolute_url())
    assert b'"@type": "Article"' in detail_resp.content
