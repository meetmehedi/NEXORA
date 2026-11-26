"""Context processors for global NEXORA site configuration and navigation."""

from apps.core.models import SiteSettings
from apps.divisions.models import Division


def site_context(request) -> dict:
    """Inject singleton SiteSettings and published divisions into all templates."""
    settings_obj = SiteSettings.get_solo()
    nav_divisions = Division.objects.published().only("name", "slug", "accent_color", "icon")
    return {
        "site_settings": settings_obj,
        "nav_divisions": nav_divisions,
    }
