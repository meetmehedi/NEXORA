"""Views for Careers & Job Openings."""

from django.views.generic import DetailView, ListView

from apps.careers.models import JobOpening


class JobListView(ListView):
    """List open roles filterable by department and employment type."""

    model = JobOpening
    template_name = "careers/job_list.html"
    context_object_name = "jobs"

    def get_queryset(self):
        qs = JobOpening.objects.published().order_by("-is_open", "order", "-created_at")
        job_type = self.request.GET.get("type", "").strip()
        department = self.request.GET.get("department", "").strip()
        if job_type and job_type in dict(JobOpening.JobType.choices):
            qs = qs.filter(job_type=job_type)
        if department:
            qs = qs.filter(department__iexact=department)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        published_jobs = JobOpening.objects.published()
        ctx["job_types"] = JobOpening.JobType.choices
        ctx["departments"] = list(
            published_jobs.values_list("department", flat=True).distinct().order_by("department")
        )
        ctx["active_type"] = self.request.GET.get("type", "").strip()
        ctx["active_department"] = self.request.GET.get("department", "").strip()
        return ctx


class JobDetailView(DetailView):
    """Single job opening detail page."""

    model = JobOpening
    template_name = "careers/job_detail.html"
    context_object_name = "job"

    def get_queryset(self):
        return JobOpening.objects.published()
