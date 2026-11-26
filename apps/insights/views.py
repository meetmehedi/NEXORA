"""Views for Insights blog listing, category/tag archives, search, and detail."""

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.generic import DetailView, ListView

from apps.core.models import Tag
from apps.insights.models import Category, Insight


class BaseInsightListView(ListView):
    """Shared pagination and sidebar taxonomy for Insights archives."""

    model = Insight
    template_name = "insights/insight_list.html"
    context_object_name = "insights"
    paginate_by = 9

    def base_queryset(self):
        return (
            Insight.objects.published()
            .select_related("author", "category")
            .prefetch_related("tags")
            .order_by("-published_at")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.order_by("order", "name")
        ctx["tags"] = Tag.objects.filter(insights__is_published=True).distinct().order_by("name")
        ctx["query"] = self.request.GET.get("q", "").strip()
        return ctx


class InsightListView(BaseInsightListView):
    """Main Insights index with search."""

    def get_queryset(self):
        qs = self.base_queryset()
        query = self.request.GET.get("q", "").strip()
        if query:
            qs = qs.filter(
                Q(title__icontains=query)
                | Q(excerpt__icontains=query)
                | Q(body__icontains=query)
            )
        return qs


class InsightCategoryView(BaseInsightListView):
    """Insights filtered by editorial category."""

    def get_queryset(self):
        self.active_category = get_object_or_404(Category, slug=self.kwargs["slug"])
        return self.base_queryset().filter(category=self.active_category)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["active_category"] = self.active_category
        return ctx


class InsightTagView(BaseInsightListView):
    """Insights filtered by tag."""

    def get_queryset(self):
        self.active_tag = get_object_or_404(Tag, slug=self.kwargs["slug"])
        return self.base_queryset().filter(tags=self.active_tag)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["active_tag"] = self.active_tag
        return ctx


class InsightDetailView(DetailView):
    """Single Insight article page with author bio, related posts, and Article JSON-LD."""

    model = Insight
    template_name = "insights/insight_detail.html"
    context_object_name = "insight"

    def get_queryset(self):
        return (
            Insight.objects.published()
            .select_related("author", "category")
            .prefetch_related("tags")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["related_insights"] = (
            Insight.objects.published()
            .exclude(pk=self.object.pk)
            .select_related("category", "author")[:3]
        )
        return ctx
