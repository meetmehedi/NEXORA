"""Admin permissions, RBAC group isolation, singleton, and CSV export tests."""

import pytest
from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.urls import reverse

from apps.careers.models import JobOpening
from apps.contact.models import ContactMessage
from apps.core.models import NewsletterSubscriber, SiteSettings


def _make_staff_user(username: str, group_name: str) -> User:
    user = User.objects.create_user(username=username, password="StrongTestPass!2026", is_staff=True)
    group = Group.objects.get(name=group_name)
    user.groups.add(group)
    return user


@pytest.mark.django_db
def test_rbac_group_permissions_and_admin_access(client, seeded_db):
    call_command("setup_roles")

    hr_user = _make_staff_user("hr_user", "HR")
    support_user = _make_staff_user("support_user", "Support")
    editor_user = _make_staff_user("editor_user", "Content Editor")
    super_admin = _make_staff_user("super_user", "Super Admin")

    # HR: JobOpening only
    client.force_login(hr_user)
    assert client.get(reverse("admin:careers_jobopening_changelist")).status_code == 200
    assert client.get(reverse("admin:contact_contactmessage_changelist")).status_code == 403
    assert client.get(reverse("admin:insights_insight_changelist")).status_code == 403

    # Support: ContactMessage & NewsletterSubscriber only
    client.force_login(support_user)
    assert client.get(reverse("admin:contact_contactmessage_changelist")).status_code == 200
    assert client.get(reverse("admin:core_newslettersubscriber_changelist")).status_code == 200
    assert client.get(reverse("admin:careers_jobopening_changelist")).status_code == 403
    assert client.get(reverse("admin:insights_insight_changelist")).status_code == 403

    # Content Editor: insights, projects, publications, products, team, FAQ — NOT jobs or contact
    client.force_login(editor_user)
    assert client.get(reverse("admin:insights_insight_changelist")).status_code == 200
    assert client.get(reverse("admin:products_product_changelist")).status_code == 200
    assert client.get(reverse("admin:projects_project_changelist")).status_code == 200
    assert client.get(reverse("admin:research_publication_changelist")).status_code == 200
    assert client.get(reverse("admin:team_teammember_changelist")).status_code == 200
    assert client.get(reverse("admin:core_faq_changelist")).status_code == 200
    assert client.get(reverse("admin:careers_jobopening_changelist")).status_code == 403
    assert client.get(reverse("admin:contact_contactmessage_changelist")).status_code == 403

    # Super Admin: full access + dashboard
    client.force_login(super_admin)
    assert client.get(reverse("admin:index")).status_code == 200
    assert client.get(reverse("admin:careers_jobopening_changelist")).status_code == 200
    assert client.get(reverse("admin:contact_contactmessage_changelist")).status_code == 200


@pytest.mark.django_db
def test_contact_message_admin_no_add_and_actions(client, seeded_db):
    support_user = _make_staff_user("support_ops", "Support")
    client.force_login(support_user)

    # Cannot add contact message from admin
    assert client.get(reverse("admin:contact_contactmessage_add")).status_code == 403

    msg = ContactMessage.objects.first()
    changelist_url = reverse("admin:contact_contactmessage_changelist")

    # Mark as read action
    resp = client.post(
        changelist_url,
        data={"action": "mark_as_read", "_selected_action": [str(msg.pk)]},
        follow=True,
    )
    assert resp.status_code == 200
    msg.refresh_from_db()
    assert msg.status == ContactMessage.Status.READ

    # Export CSV action
    csv_resp = client.post(
        changelist_url,
        data={"action": "export_as_csv", "_selected_action": [str(msg.pk)]},
    )
    assert csv_resp.status_code == 200
    assert csv_resp["Content-Type"].startswith("text/csv")
    assert msg.email.encode() in csv_resp.content


@pytest.mark.django_db
def test_newsletter_csv_export_and_sitesettings_singleton(client, seeded_db):
    super_admin = _make_staff_user("admin_ops", "Super Admin")
    client.force_login(super_admin)

    sub = NewsletterSubscriber.objects.first()
    csv_resp = client.post(
        reverse("admin:core_newslettersubscriber_changelist"),
        data={"action": "export_as_csv", "_selected_action": [str(sub.pk)]},
    )
    assert csv_resp.status_code == 200
    assert sub.email.encode() in csv_resp.content

    # SiteSettings changelist redirects to edit, add & delete forbidden
    solo = SiteSettings.get_solo()
    redirect_resp = client.get(reverse("admin:core_sitesettings_changelist"))
    assert redirect_resp.status_code == 302
    assert reverse("admin:core_sitesettings_change", args=[solo.pk]) in redirect_resp.url
    assert client.get(reverse("admin:core_sitesettings_add")).status_code == 403
    assert client.get(reverse("admin:core_sitesettings_delete", args=[solo.pk])).status_code == 403


@pytest.mark.django_db
def test_admin_dashboard_kpis_inlines_and_history_render(client, seeded_db):
    from apps.products.models import Product

    super_admin = _make_staff_user("dash_admin", "Super Admin")
    client.force_login(super_admin)

    dash_resp = client.get(reverse("admin:index"))
    assert dash_resp.status_code == 200
    assert b"NEXORA Operations Console" in dash_resp.content
    assert b"New Contact Messages" in dash_resp.content
    assert b"Products by Status" in dash_resp.content
    assert b"Latest Insights" in dash_resp.content

    product = Product.objects.first()
    assert client.get(reverse("admin:divisions_division_changelist")).status_code == 200
    assert client.get(reverse("admin:products_product_change", args=[product.pk])).status_code == 200
    assert client.get(reverse("admin:products_product_history", args=[product.pk])).status_code == 200
