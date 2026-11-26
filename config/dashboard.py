"""Custom dashboard callback for NEXORA Unfold Admin."""

from django.db.models import Count
from django.urls import reverse

from apps.careers.models import JobOpening
from apps.contact.models import ContactMessage
from apps.core.models import NewsletterSubscriber
from apps.insights.models import Insight
from apps.products.models import Product


def dashboard_callback(request, context: dict) -> dict:
    """Populate NEXORA operational KPIs and quick links on the admin index."""
    user = request.user

    unread_messages_count = ContactMessage.objects.filter(
        status=ContactMessage.Status.NEW
    ).count()
    total_messages_count = ContactMessage.objects.count()
    subscribers_count = NewsletterSubscriber.objects.count()
    confirmed_subscribers_count = NewsletterSubscriber.objects.filter(
        is_confirmed=True
    ).count()
    published_insights_count = Insight.objects.published().count()
    open_jobs_count = JobOpening.objects.published().filter(is_open=True).count()

    status_counts_raw = dict(
        Product.objects.values("status").annotate(total=Count("id")).values_list("status", "total")
    )
    total_products = sum(status_counts_raw.values()) or 1
    status_styles = {
        Product.Status.IDEA: "bg-amber-500",
        Product.Status.IN_DEVELOPMENT: "bg-indigo-500",
        Product.Status.BETA: "bg-sky-500",
        Product.Status.LIVE: "bg-emerald-500",
    }
    products_by_status = [
        {
            "key": key,
            "label": label,
            "count": status_counts_raw.get(key, 0),
            "percent": round((status_counts_raw.get(key, 0) / total_products) * 100),
            "bar_class": status_styles.get(key, "bg-primary-500"),
        }
        for key, label in Product.Status.choices
    ]

    latest_insights = (
        Insight.objects.select_related("category", "author")
        .order_by("-published_at")[:5]
    )
    recent_messages = ContactMessage.objects.order_by("-created_at")[:5]

    quick_actions = []
    if user.has_perm("insights.add_insight"):
        quick_actions.append(
            {"label": "New Insight", "url": reverse("admin:insights_insight_add"), "icon": "edit_note"}
        )
    if user.has_perm("products.add_product"):
        quick_actions.append(
            {"label": "New Product", "url": reverse("admin:products_product_add"), "icon": "add_box"}
        )
    if user.has_perm("research.add_publication"):
        quick_actions.append(
            {"label": "New Publication", "url": reverse("admin:research_publication_add"), "icon": "science"}
        )
    if user.has_perm("careers.add_jobopening"):
        quick_actions.append(
            {"label": "New Job Opening", "url": reverse("admin:careers_jobopening_add"), "icon": "work"}
        )
    if user.has_perm("contact.view_contactmessage"):
        quick_actions.append(
            {
                "label": "Unread Inbox",
                "url": f"{reverse('admin:contact_contactmessage_changelist')}?status__exact=new",
                "icon": "mark_email_unread",
            }
        )
    if user.has_perm("core.change_sitesettings"):
        quick_actions.append(
            {"label": "Site Settings", "url": reverse("admin:core_sitesettings_changelist"), "icon": "tune"}
        )

    context.update(
        {
            "kpi": {
                "unread_messages": unread_messages_count,
                "total_messages": total_messages_count,
                "subscribers": subscribers_count,
                "confirmed_subscribers": confirmed_subscribers_count,
                "published_insights": published_insights_count,
                "open_jobs": open_jobs_count,
                "total_products": sum(status_counts_raw.values()),
            },
            "products_by_status": products_by_status,
            "latest_insights": latest_insights,
            "recent_messages": recent_messages,
            "quick_actions": quick_actions,
            "can_view_messages": user.has_perm("contact.view_contactmessage"),
            "can_view_insights": user.has_perm("insights.view_insight"),
            "can_view_products": user.has_perm("products.view_product"),
            "can_view_jobs": user.has_perm("careers.view_jobopening"),
            "can_view_subscribers": user.has_perm("core.view_newslettersubscriber"),
        }
    )
    return context
