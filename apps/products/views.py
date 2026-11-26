"""Views for NEXORA Products & Ventures."""

from django.views.generic import DetailView, ListView

from apps.divisions.models import Division
from apps.products.models import Product


class ProductListView(ListView):
    """Filterable catalog of NEXORA's own products and ventures."""

    model = Product
    template_name = "products/product_list.html"
    context_object_name = "products"

    def get_queryset(self):
        qs = Product.objects.published().select_related("division").order_by("-is_featured", "order", "name")
        division_slug = self.request.GET.get("division", "").strip()
        status = self.request.GET.get("status", "").strip()
        if division_slug:
            qs = qs.filter(division__slug=division_slug)
        if status and status in dict(Product.Status.choices):
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["divisions"] = Division.objects.published().order_by("order", "name")
        ctx["status_choices"] = Product.Status.choices
        ctx["active_division"] = self.request.GET.get("division", "").strip()
        ctx["active_status"] = self.request.GET.get("status", "").strip()
        return ctx


class ProductDetailView(DetailView):
    """Detailed product view with status badge and screenshot gallery."""

    model = Product
    template_name = "products/product_detail.html"
    context_object_name = "product"

    def get_queryset(self):
        return Product.objects.published().select_related("division").prefetch_related("screenshots")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["related_products"] = (
            Product.objects.published()
            .exclude(pk=self.object.pk)
            .select_related("division")[:3]
        )
        return ctx
