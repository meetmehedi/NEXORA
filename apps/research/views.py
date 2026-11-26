"""Views for Research & Publications archive."""

from django.db.models import Q
from django.views.generic import ListView

from apps.core.models import Tag
from apps.research.models import Publication


class PublicationListView(ListView):
    """Filterable publications list supporting year, status, tag, and keyword search."""

    model = Publication
    template_name = "research/publication_list.html"
    context_object_name = "publications"

    def get_template_names(self):
        if self.request.headers.get("HX-Request") == "true":
            return ["research/_publication_results.html"]
        return [self.template_name]

    def get_queryset(self):
        qs = (
            Publication.objects.published()
            .select_related("division")
            .prefetch_related("tags")
            .order_by("-year", "order", "title")
        )
        year = self.request.GET.get("year", "").strip()
        status = self.request.GET.get("status", "").strip()
        tag_slug = self.request.GET.get("tag", "").strip()
        query = self.request.GET.get("q", "").strip()

        if year.isdigit():
            qs = qs.filter(year=int(year))
        if status and status in dict(Publication.Status.choices):
            qs = qs.filter(status=status)
        if tag_slug:
            qs = qs.filter(tags__slug=tag_slug).distinct()
        if query:
            qs = qs.filter(
                Q(title__icontains=query)
                | Q(authors__icontains=query)
                | Q(venue__icontains=query)
                | Q(abstract__icontains=query)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        all_pubs = Publication.objects.published()
        ctx["years"] = list(
            all_pubs.values_list("year", flat=True).distinct().order_by("-year")
        )
        ctx["status_choices"] = Publication.Status.choices
        ctx["tags"] = Tag.objects.filter(publications__is_published=True).distinct().order_by("name")
        ctx["active_year"] = self.request.GET.get("year", "").strip()
        ctx["active_status"] = self.request.GET.get("status", "").strip()
        ctx["active_tag"] = self.request.GET.get("tag", "").strip()
        ctx["query"] = self.request.GET.get("q", "").strip()
        ctx["has_any_publications"] = all_pubs.exists()
        return ctx
