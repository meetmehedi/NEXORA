"""Tests for Contact form (validation, honeypot, rate limiting, email) and Newsletter."""

import pytest
from django.core import mail
from django.urls import reverse

from apps.contact.models import ContactMessage
from apps.core.models import NewsletterSubscriber


@pytest.mark.django_db
def test_contact_form_success_and_email(client):
    url = reverse("contact:index")
    payload = {
        "name": "Amina Rahman",
        "email": "amina@example.org",
        "phone": "+8801700000001",
        "subject": ContactMessage.Subject.RESEARCH,
        "message": "Interested in collaborating with NEXORA Labs.",
        "website": "",
    }
    resp = client.post(url, data=payload, follow=True)
    assert resp.status_code == 200
    assert ContactMessage.objects.filter(email="amina@example.org").exists()
    assert len(mail.outbox) == 1
    assert "Amina Rahman" in mail.outbox[0].subject


@pytest.mark.django_db
def test_contact_form_validation_errors(client):
    url = reverse("contact:index")
    resp = client.post(url, data={"name": "", "email": "not-an-email", "subject": "project", "message": ""})
    assert resp.status_code == 200
    assert ContactMessage.objects.count() == 0
    assert resp.context["form"].errors


@pytest.mark.django_db
def test_contact_form_honeypot_blocks_bot(client):
    url = reverse("contact:index")
    resp = client.post(
        url,
        data={
            "name": "Spam Bot",
            "email": "bot@spam.example",
            "subject": "other",
            "message": "Buy links now",
            "website": "https://spam.example",
        },
        follow=True,
    )
    assert resp.status_code == 200
    assert ContactMessage.objects.count() == 0
    assert len(mail.outbox) == 0


@pytest.mark.django_db
def test_contact_form_rate_limiting(client):
    url = reverse("contact:index")
    payload = {
        "name": "Tester",
        "email": "tester@example.org",
        "subject": "project",
        "message": "Hello NEXORA",
        "website": "",
    }
    for _ in range(5):
        resp = client.post(url, data=payload)
        assert resp.status_code == 302

    # 6th attempt within the same hour from the same IP should be blocked
    blocked_resp = client.post(url, data=payload)
    assert blocked_resp.status_code == 200
    assert b"Too many messages submitted" in blocked_resp.content
    assert ContactMessage.objects.count() == 5


@pytest.mark.django_db
def test_newsletter_subscription_and_duplicate(client):
    url = reverse("core:newsletter_subscribe")
    resp = client.post(url, data={"email": "reader@example.org", "website": ""}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    assert NewsletterSubscriber.objects.filter(email="reader@example.org").exists()

    dup_resp = client.post(url, data={"email": "reader@example.org", "website": ""}, HTTP_HX_REQUEST="true")
    assert dup_resp.status_code == 200
    assert b"already on our newsletter list" in dup_resp.content
    assert NewsletterSubscriber.objects.count() == 1
