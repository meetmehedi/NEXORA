"""Views for NEXORA Divisions."""

from django.views.generic import DetailView, ListView

from apps.divisions.models import Division


class DivisionListView(ListView):
    """List all published NEXORA divisions."""

    model = Division
    template_name = "divisions/division_list.html"
    context_object_name = "divisions"

    def get_queryset(self):
        return Division.objects.published().order_by("order", "name")


class DivisionDetailView(DetailView):
    """Detailed division view aggregating services, products, projects, research, and team."""

    model = Division
    template_name = "divisions/division_detail.html"
    context_object_name = "division"

    def get_queryset(self):
        return Division.objects.published()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        division = self.object
        ctx["services"] = division.services.filter(is_published=True).order_by("order", "title")
        ctx["products"] = division.products.filter(is_published=True).order_by("order", "name")
        ctx["projects"] = (
            division.projects.filter(is_published=True)
            .prefetch_related("tech_stack")
            .order_by("order", "-created_at")
        )
        ctx["publications"] = (
            division.publications.filter(is_published=True)
            .prefetch_related("tags")
            .order_by("-year", "order")
        )
        ctx["team_members"] = division.team_members.filter(is_published=True).order_by("-is_founder", "order")
        return ctx
