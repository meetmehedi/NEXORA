"""Views for NEXORA Services and Dual Business Model."""

from django.views.generic import ListView

from apps.divisions.models import Division
from apps.products.models import Product
from apps.services.models import Service


class ServiceListView(ListView):
    """Display NEXORA client services grouped by division alongside own products."""

    model = Service
    template_name = "services/service_list.html"
    context_object_name = "services"

    def get_queryset(self):
        return Service.objects.published().select_related("division").order_by("division__order", "order", "title")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["divisions"] = (
            Division.objects.published()
            .prefetch_related("services")
            .order_by("order", "name")
        )
        ctx["own_products"] = (
            Product.objects.published()
            .select_related("division")
            .order_by("-is_featured", "order")[:4]
        )
        return ctx
