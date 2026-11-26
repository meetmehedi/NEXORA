"""Management command to create and sync NEXORA RBAC Django groups."""

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create or update NEXORA role groups: Super Admin, Content Editor, HR, Support."

    def handle(self, *args, **options):
        all_perms = Permission.objects.all()

        # 1. Super Admin: full permissions across all models
        super_admin, _ = Group.objects.get_or_create(name="Super Admin")
        super_admin.permissions.set(all_perms)

        # 2. Content Editor: insights, projects, publications, products, team, FAQ (+ supporting taxonomy)
        content_models = {
            ("insights", "insight"),
            ("insights", "category"),
            ("core", "tag"),
            ("projects", "project"),
            ("projects", "projectimage"),
            ("research", "publication"),
            ("products", "product"),
            ("products", "productscreenshot"),
            ("team", "teammember"),
            ("core", "faq"),
            ("core", "value"),
            ("core", "partner"),
        }
        content_perms = [
            p
            for p in all_perms.select_related("content_type")
            if (p.content_type.app_label, p.content_type.model) in content_models
            or (
                p.content_type.app_label == "divisions"
                and p.content_type.model == "division"
                and p.codename == "view_division"
            )
        ]
        content_editor, _ = Group.objects.get_or_create(name="Content Editor")
        content_editor.permissions.set(content_perms)

        # 3. HR: job openings only
        hr_perms = Permission.objects.filter(
            content_type__app_label="careers",
            content_type__model="jobopening",
        )
        hr_group, _ = Group.objects.get_or_create(name="HR")
        hr_group.permissions.set(hr_perms)

        # 4. Support: contact messages and newsletter subscribers only
        support_models = {
            ("contact", "contactmessage"),
            ("core", "newslettersubscriber"),
        }
        support_perms = [
            p
            for p in all_perms.select_related("content_type")
            if (p.content_type.app_label, p.content_type.model) in support_models
        ]
        support_group, _ = Group.objects.get_or_create(name="Support")
        support_group.permissions.set(support_perms)

        self.stdout.write(
            self.style.SUCCESS(
                "Synced RBAC groups: Super Admin, Content Editor, HR, Support."
            )
        )
