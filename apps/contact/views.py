"""Views for Contact inquiry form, rate limiting, email notification, and FAQs."""

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.core.mail import send_mail
from django.urls import reverse_lazy
from django.views.generic import FormView

from apps.contact.forms import ContactForm
from apps.core.models import FAQ, SiteSettings


def get_client_ip(request) -> str:
    """Extract client IP address safely."""
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "") or "0.0.0.0"


class ContactView(FormView):
    """Public contact page with honeypot, IP rate limit, email notification, and FAQ accordion."""

    template_name = "contact/contact.html"
    form_class = ContactForm
    success_url = reverse_lazy("contact:index")

    RATE_LIMIT_MAX = 5
    RATE_LIMIT_WINDOW_SECONDS = 3600

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["faqs"] = FAQ.objects.published().order_by("order", "id")
        return ctx

    def post(self, request, *args, **kwargs):
        # Honeypot check before rate-limit / validation
        if request.POST.get("website", "").strip():
            messages.success(
                request,
                "Thank you for reaching out. Our team will review your message shortly.",
            )
            return self.form_valid_honeypot()

        ip = get_client_ip(request)
        rate_key = f"nexora_contact_rl:{ip}"
        attempts = cache.get(rate_key, 0)
        if attempts >= self.RATE_LIMIT_MAX:
            form = self.get_form()
            form.add_error(
                None,
                "Too many messages submitted from your network recently. Please wait before trying again.",
            )
            return self.form_invalid(form)

        return super().post(request, *args, **kwargs)

    def form_valid_honeypot(self):
        from django.shortcuts import redirect

        return redirect(self.get_success_url())

    def form_valid(self, form: ContactForm):
        ip = get_client_ip(self.request)
        rate_key = f"nexora_contact_rl:{ip}"
        attempts = cache.get(rate_key, 0)
        cache.set(rate_key, attempts + 1, self.RATE_LIMIT_WINDOW_SECONDS)

        contact_msg = form.save(commit=False)
        contact_msg.ip_address = ip
        contact_msg.user_agent = self.request.META.get("HTTP_USER_AGENT", "")[:500]
        contact_msg.save()

        site_settings = SiteSettings.get_solo()
        recipient = site_settings.contact_email or getattr(
            settings, "CONTACT_NOTIFICATION_EMAIL", "hello@nexora.example"
        )
        send_mail(
            subject=f"[NEXORA Contact] {contact_msg.get_subject_display()} — {contact_msg.name}",
            message=(
                f"New inquiry submitted on NEXORA:\n\n"
                f"Name: {contact_msg.name}\n"
                f"Email: {contact_msg.email}\n"
                f"Phone: {contact_msg.phone or 'N/A'}\n"
                f"Subject: {contact_msg.get_subject_display()}\n"
                f"IP: {contact_msg.ip_address or 'N/A'}\n\n"
                f"Message:\n{contact_msg.message}\n"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=True,
        )

        messages.success(
            self.request,
            "Thank you for contacting NEXORA. Your message has been received and our team will respond soon.",
        )
        return super().form_valid(form)
