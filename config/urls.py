"""Root URL configuration for NEXORA."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.core.views import RobotsTxtView
from config.sitemaps import SITEMAPS

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("ckeditor5/", include("django_ckeditor_5.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", RobotsTxtView.as_view(), name="robots_txt"),
    path("", include("apps.core.urls")),
    path("divisions/", include("apps.divisions.urls")),
    path("services/", include("apps.services.urls")),
    path("products/", include("apps.products.urls")),
    path("projects/", include("apps.projects.urls")),
    path("research/", include("apps.research.urls")),
    path("team/", include("apps.team.urls")),
    path("insights/", include("apps.insights.urls")),
    path("careers/", include("apps.careers.urls")),
    path("contact/", include("apps.contact.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "apps.core.views.custom_404"
handler500 = "apps.core.views.custom_500"
