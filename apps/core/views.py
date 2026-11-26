"""Core views: Home, About, Legal pages, Newsletter, Robots.txt, and Error Handlers."""

from django.conf import settings
from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views import View
from django.views.generic import TemplateView

from apps.core.forms import NewsletterForm
from apps.core.models import NewsletterSubscriber, Partner, Value
from apps.divisions.models import Division
from apps.insights.models import Insight
from apps.products.models import Product
from apps.projects.models import Project
from apps.research.models import Publication


class HomeView(TemplateView):
    """Corporate landing page showcasing NEXORA's aura, divisions, products, projects, and research."""

    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["divisions"] = Division.objects.published().order_by("order", "name")
        ctx["featured_products"] = (
            Product.objects.published()
            .select_related("division")
            .order_by("-is_featured", "order", "name")[:3]
        )
        ctx["featured_projects"] = (
            Project.objects.published()
            .select_related("division")
            .prefetch_related("tech_stack")
            .order_by("-is_featured", "order", "-created_at")[:3]
        )
        ctx["recent_publications"] = (
            Publication.objects.published()
            .select_related("division")
            .prefetch_related("tags")
            .order_by("-year", "order")[:3]
        )
        ctx["latest_insights"] = (
            Insight.objects.published()
            .select_related("category", "author")
            .order_by("-published_at")[:3]
        )
        ctx["values"] = Value.objects.published().order_by("order", "id")
        ctx["partners"] = Partner.objects.published().order_by("order", "name")
        return ctx


class AboutView(TemplateView):
    """Company story, mission, vision, core values, timeline, and partners."""

    template_name = "core/about.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["values"] = Value.objects.published().order_by("order", "id")
        ctx["partners"] = Partner.objects.published().order_by("order", "name")
        ctx["milestones"] = [
            {
                "period": "Origin (Placeholder)",
                "title": "Founded by Student Innovators in Bangladesh",
                "description": (
                    "NEXORA began as an independent initiative uniting student researchers, "
                    "software engineers, and security practitioners around a shared ambition."
                ),
            },
            {
                "period": "Structure (Placeholder)",
                "title": "Four Pillars: Labs, Systems, Secure & Ventures",
                "description": (
                    "Organized into four complementary divisions bridging academic R&D, "
                    "production software, defensive security, and venture incubation."
                ),
            },
            {
                "period": "Dual Model (Placeholder)",
                "title": "Client Services & In-House Product Ecosystem",
                "description": (
                    "Delivering high-trust client engagements while reinvesting learnings into "
                    "independent NEXORA products and open research."
                ),
            },
        ]
        return ctx


class PrivacyView(TemplateView):
    """Privacy policy and cookie usage disclosure."""

    template_name = "core/privacy.html"


class TermsView(TemplateView):
    """Terms of use page."""

    template_name = "core/terms.html"


class NewsletterSubscribeView(View):
    """Handle newsletter signups from footer via HTMX or standard POST."""

    def post(self, request: HttpRequest) -> HttpResponse:
        form = NewsletterForm(request.POST)
        is_htmx = request.headers.get("HX-Request") == "true"

        if form.is_valid():
            email = form.cleaned_data["email"].strip().lower()
            subscriber, created = NewsletterSubscriber.objects.get_or_create(
                email=email,
                defaults={"is_confirmed": False},
            )
            msg = (
                "Thank you for subscribing to NEXORA updates."
                if created
                else "You are already on our newsletter list."
            )
            if is_htmx:
                return render(
                    request,
                    "partials/_newsletter_feedback.html",
                    {"success": True, "feedback_message": msg},
                )
            messages.success(request, msg)
        else:
            err = "Please enter a valid email address."
            if is_htmx:
                return render(
                    request,
                    "partials/_newsletter_feedback.html",
                    {"success": False, "feedback_message": err},
                )
            messages.error(request, err)

        next_url = request.META.get("HTTP_REFERER") or reverse("core:home")
        return redirect(next_url)


class RobotsTxtView(TemplateView):
    """Dynamic robots.txt referencing sitemap and disallowing admin URL."""

    template_name = "robots.txt"
    content_type = "text/plain"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["admin_path"] = f"/{settings.ADMIN_URL.lstrip('/')}"
        ctx["sitemap_url"] = f"{settings.SITE_URL}/sitemap.xml"
        return ctx


def custom_404(request: HttpRequest, exception=None) -> HttpResponse:
    """Branded 404 error handler."""
    return render(request, "404.html", status=404)


def custom_500(request: HttpRequest) -> HttpResponse:
    """Branded 500 error handler."""
    return render(request, "500.html", status=500)
