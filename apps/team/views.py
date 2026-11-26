"""Views for NEXORA Team directory."""

from django.views.generic import ListView

from apps.team.models import TeamMember


class TeamListView(ListView):
    """Public team directory highlighting founders and division contributors."""

    model = TeamMember
    template_name = "team/team_list.html"
    context_object_name = "members"

    def get_queryset(self):
        return TeamMember.objects.published().select_related("division").order_by("-is_founder", "order", "name")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        members = list(ctx["members"])
        ctx["founders"] = [m for m in members if m.is_founder]
        ctx["team_members"] = [m for m in members if not m.is_founder]
        return ctx
