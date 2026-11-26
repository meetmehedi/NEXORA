"""Views for Projects & Case Studies."""

from django.views.generic import DetailView, ListView

from apps.core.models import Tag
from apps.divisions.models import Division
from apps.projects.models import Project


class ProjectListView(ListView):
    """Filterable list of engineering, research, and security case studies."""

    model = Project
    template_name = "projects/project_list.html"
    context_object_name = "projects"

    def get_queryset(self):
        qs = (
            Project.objects.published()
            .select_related("division")
            .prefetch_related("tech_stack")
            .order_by("-is_featured", "order", "-created_at")
        )
        division_slug = self.request.GET.get("division", "").strip()
        tag_slug = self.request.GET.get("tag", "").strip()
        if division_slug:
            qs = qs.filter(division__slug=division_slug)
        if tag_slug:
            qs = qs.filter(tech_stack__slug=tag_slug).distinct()
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["divisions"] = Division.objects.published().order_by("order", "name")
        ctx["tags"] = Tag.objects.filter(projects__is_published=True).distinct().order_by("name")
        ctx["active_division"] = self.request.GET.get("division", "").strip()
        ctx["active_tag"] = self.request.GET.get("tag", "").strip()
        return ctx


class ProjectDetailView(DetailView):
    """Detailed case study page (Problem / Solution / Results + gallery)."""

    model = Project
    template_name = "projects/project_detail.html"
    context_object_name = "project"

    def get_queryset(self):
        return (
            Project.objects.published()
            .select_related("division")
            .prefetch_related("tech_stack", "gallery")
        )
