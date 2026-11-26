"""XML Sitemap definitions for NEXORA."""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.careers.models import JobOpening
from apps.divisions.models import Division
from apps.insights.models import Insight
from apps.products.models import Product
from apps.projects.models import Project


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return [
            "core:home",
            "core:about",
            "divisions:list",
            "services:list",
            "products:list",
            "projects:list",
            "research:list",
            "team:list",
            "insights:list",
            "careers:list",
            "contact:index",
            "core:privacy",
            "core:terms",
        ]

    def location(self, item):
        return reverse(item)


class DivisionSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return Division.objects.published()

    def lastmod(self, obj):
        return obj.updated_at


class ProductSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return Product.objects.published()

    def lastmod(self, obj):
        return obj.updated_at


class ProjectSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return Project.objects.published()

    def lastmod(self, obj):
        return obj.updated_at


class InsightSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return Insight.objects.published()

    def lastmod(self, obj):
        return obj.updated_at


class JobOpeningSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6

    def items(self):
        return JobOpening.objects.published().filter(is_open=True)

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {
    "static": StaticViewSitemap,
    "divisions": DivisionSitemap,
    "products": ProductSitemap,
    "projects": ProjectSitemap,
    "insights": InsightSitemap,
    "careers": JobOpeningSitemap,
}
