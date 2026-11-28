"""Management command to seed NEXORA core data and clearly labeled placeholders."""

from datetime import timedelta
from getpass import getpass

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.careers.models import JobOpening
from apps.contact.models import ContactMessage
from apps.core.models import FAQ, NewsletterSubscriber, Partner, SiteSettings, Tag, Value
from apps.divisions.models import Division
from apps.insights.models import Category, Insight
from apps.products.models import Product
from apps.projects.models import Project
from apps.research.models import Publication
from apps.services.models import Service
from apps.team.models import TeamMember


class Command(BaseCommand):
    help = "Seed NEXORA divisions, values, settings, RBAC roles, and clearly marked placeholder content."

    def add_arguments(self, parser):
        parser.add_argument(
            "--no-input",
            action="store_true",
            help="Skip interactive superuser creation prompt.",
        )

    def handle(self, *args, **options):
        call_command("setup_roles", stdout=self.stdout)

        # 1. SiteSettings (singleton)
        settings_obj = SiteSettings.get_solo()
        settings_obj.company_name = "NEXORA"
        settings_obj.tagline = "Building What's Next."
        settings_obj.mission = (
            "To empower innovators worldwide through technology, research "
            "and entrepreneurship, transforming ambitious ideas into solutions that create "
            "meaningful global impact."
        )
        settings_obj.vision = (
            "To become a globally recognized innovation ecosystem where young minds build "
            "technologies, businesses and solutions that shape the future."
        )
        settings_obj.contact_email = "hello@nexora.example"
        settings_obj.phone = "+1 000-000-0000 (Placeholder)"
        settings_obj.address = "Global Operations (Placeholder Office Address)"
        settings_obj.footer_text = (
            "NEXORA — Global innovation company delivering research, ML, full stack, ETL, DevOps & automation solutions."
        )
        settings_obj.default_seo_title = "NEXORA — Building What's Next."
        settings_obj.default_seo_description = (
            "Global innovation company delivering research, ML-integrated projects, full stack development, "
            "ETL, DevOps, CI/CD, and automation solutions worldwide."
        )
        settings_obj.save()

        # 2. Core Values (real company values)
        values_data = [
            ("Innovation", "Challenge conventional thinking and explore bold architectures.", "sparkles", 1),
            ("Collaboration", "Build together, grow together across disciplines and teams.", "users", 2),
            ("Research", "Decide through knowledge, rigorous experimentation, and evidence.", "microscope", 3),
            ("Execution", "Turn ambitious ideas into reliable, real-world impact.", "rocket", 4),
            ("Integrity", "Create technology responsibly with security and ethics at the core.", "shield", 5),
        ]
        for title, desc, icon, order in values_data:
            Value.objects.update_or_create(
                title=title,
                defaults={"description": desc, "icon": icon, "order": order, "is_published": True},
            )

        # 3. Divisions (4 real NEXORA pillars)
        divisions_data = [
            {
                "name": "NEXORA Labs",
                "slug": "nexora-labs",
                "short_description": "Applied R&D, AI/ML experimentation, and peer-reviewed publications.",
                "long_description": (
                    "<p><strong>NEXORA Labs</strong> is our dedicated research and development arm. "
                    "We investigate machine learning systems, data modeling, and foundational computing "
                    "challenges—turning empirical findings into open knowledge and production prototypes.</p>"
                    "<p>We collaborate on joint research initiatives while incubating internal R&amp;D breakthroughs.</p>"
                ),
                "icon": "microscope",
                "accent_color": "#818CF8",
                "order": 1,
            },
            {
                "name": "NEXORA Systems",
                "slug": "nexora-systems",
                "short_description": "Custom software engineering, workflow automation, ETL pipelines, and SaaS products.",
                "long_description": (
                    "<p><strong>NEXORA Systems</strong> designs and ships resilient software platforms, "
                    "automated data pipelines (ETL/ELT), and scalable SaaS applications for both partner "
                    "organizations and NEXORA's own product portfolio.</p>"
                ),
                "icon": "cpu",
                "accent_color": "#38BDF8",
                "order": 2,
            },
            {
                "name": "NEXORA Secure",
                "slug": "nexora-secure",
                "short_description": "Security assessments, threat modeling, and hardened application engineering.",
                "long_description": (
                    "<p><strong>NEXORA Secure</strong> helps teams build responsibly from day one through "
                    "web and infrastructure security assessments, code review, and defensive engineering practices.</p>"
                ),
                "icon": "shield",
                "accent_color": "#34D399",
                "order": 3,
            },
            {
                "name": "NEXORA Ventures",
                "slug": "nexora-ventures",
                "short_description": "Venture building, product incubation, and technical entrepreneurship.",
                "long_description": (
                    "<p><strong>NEXORA Ventures</strong> empowers founders and builders worldwide to take "
                    "early ideas from validation and prototype to sustainable ventures.</p>"
                ),
                "icon": "rocket",
                "accent_color": "#FB923C",
                "order": 4,
            },
        ]
        divisions = {}
        for d in divisions_data:
            obj, _ = Division.objects.update_or_create(slug=d["slug"], defaults={**d, "is_published": True})
            divisions[d["slug"]] = obj

        # 4. Tags
        tags_map = {}
        for tag_name in ["Python", "Django", "PyTorch", "ETL", "AppSec", "SaaS", "NLP", "PostgreSQL"]:
            tag, _ = Tag.objects.get_or_create(name=tag_name)
            tags_map[tag_name] = tag

        # 5. Services (covering all global NEXORA offerings)
        services_data = [
            (
                "nexora-labs",
                "Research & Empirical R&D",
                "research-empirical-rd",
                "Applied scientific and technical research, literature synthesis, reproducible experiments, and publication-grade benchmarks.",
                "microscope",
                1,
            ),
            (
                "nexora-labs",
                "ML-Integrated Projects",
                "ml-integrated-projects",
                "Custom machine learning models, LLM/RAG workflows, computer vision, NLP, and production ML integration.",
                "cpu",
                2,
            ),
            (
                "nexora-systems",
                "Full Stack Development",
                "full-stack-development",
                "End-to-end architecture covering modern frontends, resilient backend APIs, database modeling, and cloud deployment.",
                "code",
                1,
            ),
            (
                "nexora-systems",
                "Web App Engineering",
                "web-app-engineering",
                "High-performance, responsive web applications, SaaS platforms, dashboards, and progressive web apps.",
                "rocket",
                2,
            ),
            (
                "nexora-systems",
                "ETL & Data Pipelines",
                "etl-data-pipelines",
                "Fault-tolerant ingestion, transformation, warehouse modeling, and automated analytics pipelines.",
                "database",
                3,
            ),
            (
                "nexora-systems",
                "Workflow & Process Automation",
                "workflow-process-automation",
                "Intelligent task automation, API integrations, scheduled bots, and operational workflow orchestration.",
                "sparkles",
                4,
            ),
            (
                "nexora-secure",
                "DevOps & Cloud Infrastructure",
                "devops-cloud-infrastructure",
                "Containerization with Docker/Kubernetes, infrastructure-as-code, observability, and hardened cloud deployments.",
                "shield",
                1,
            ),
            (
                "nexora-secure",
                "CI/CD Pipeline Automation",
                "cicd-pipeline-automation",
                "Automated build, test, security scanning, and zero-downtime deployment pipelines for rapid, reliable releases.",
                "cpu",
                2,
            ),
            (
                "nexora-ventures",
                "End-to-End Project Delivery",
                "end-to-end-project-delivery",
                "Dedicated technical project scoping, MVP co-building, architecture design, and launch support for global clients.",
                "rocket",
                1,
            ),
        ]
        for div_slug, title, slug, summary, icon, order in services_data:
            Service.objects.update_or_create(
                slug=slug,
                defaults={
                    "division": divisions[div_slug],
                    "title": title,
                    "summary": summary,
                    "details": f"<p>{summary}</p>",
                    "icon": icon,
                    "order": order,
                    "is_published": True,
                },
            )

        # 6. Products (own products across statuses, clearly placeholder)
        products_data = [
            {
                "name": "AuraFlow ETL (Placeholder)",
                "slug": "auraflow-etl-placeholder",
                "tagline": "[Placeholder] Lightweight declarative ETL orchestrator for small engineering teams.",
                "status": Product.Status.BETA,
                "division": divisions["nexora-systems"],
                "is_featured": True,
                "order": 1,
            },
            {
                "name": "CiteLens Scholar (Placeholder)",
                "slug": "citelens-scholar-placeholder",
                "tagline": "[Placeholder] Structured literature synthesis assistant built by NEXORA Labs.",
                "status": Product.Status.IN_DEVELOPMENT,
                "division": divisions["nexora-labs"],
                "is_featured": True,
                "order": 2,
            },
            {
                "name": "GateCheck Audit Kit (Placeholder)",
                "slug": "gatecheck-audit-kit-placeholder",
                "tagline": "[Placeholder] Automated pre-release security hygiene checklist and header scanner.",
                "status": Product.Status.LIVE,
                "division": divisions["nexora-secure"],
                "is_featured": False,
                "order": 3,
            },
            {
                "name": "CampusLaunchpad (Placeholder)",
                "slug": "campuslaunchpad-placeholder",
                "tagline": "[Placeholder] Collaborative venture toolkit for founders worldwide.",
                "status": Product.Status.IDEA,
                "division": divisions["nexora-ventures"],
                "is_featured": False,
                "order": 4,
            },
        ]
        for p in products_data:
            Product.objects.update_or_create(
                slug=p["slug"],
                defaults={
                    **p,
                    "description": (
                        f"<p>{p['tagline']}</p>"
                        "<p>This is a placeholder product entry seeded for demonstration. "
                        "Update details, screenshots, and live links in NEXORA Admin.</p>"
                    ),
                    "is_published": True,
                },
            )

        # 7. Projects / Case Studies (no invented clients or fake metrics)
        proj1, _ = Project.objects.update_or_create(
            slug="unified-research-data-pipeline-placeholder",
            defaults={
                "title": "[Placeholder] Unified Research & Analytics Data Pipeline",
                "client_name": "",
                "division": divisions["nexora-systems"],
                "problem": "<p>[Placeholder] Fragmented spreadsheets and manual exports slowed down weekly analysis across teams.</p>",
                "solution": "<p>[Placeholder] Designed an automated Python + PostgreSQL ingestion pipeline with schema validation and scheduled health alerts.</p>",
                "results": "<p>[Placeholder] Replaced manual collection steps with a single reproducible pipeline. Replace with real verified project outcomes when ready.</p>",
                "is_featured": True,
                "order": 1,
                "is_published": True,
            },
        )
        proj1.tech_stack.set([tags_map["Python"], tags_map["ETL"], tags_map["PostgreSQL"]])

        proj2, _ = Project.objects.update_or_create(
            slug="web-application-hardening-review-placeholder",
            defaults={
                "title": "[Placeholder] Web Application Security & Hardening Review",
                "client_name": "",
                "division": divisions["nexora-secure"],
                "problem": "<p>[Placeholder] An early-stage web platform needed systematic verification of authentication, headers, and access controls prior to launch.</p>",
                "solution": "<p>[Placeholder] Conducted a structured OWASP-aligned assessment covering session handling, CSRF protection, and role boundaries.</p>",
                "results": "<p>[Placeholder] Delivered prioritized remediation notes and verification tests. Replace with real verified outcomes when ready.</p>",
                "is_featured": True,
                "order": 2,
                "is_published": True,
            },
        )
        proj2.tech_stack.set([tags_map["Django"], tags_map["AppSec"]])

        # 8. Publications (multiple years/statuses/tags)
        pub1, _ = Publication.objects.update_or_create(
            title="[Placeholder] Resource-Efficient Document Representation for Low-Resource Languages",
            defaults={
                "authors": "NEXORA Labs Research Group (Placeholder Authors)",
                "venue": "Workshop / Conference Venue (Placeholder)",
                "year": 2026,
                "status": Publication.Status.UNDER_REVIEW,
                "division": divisions["nexora-labs"],
                "abstract": "Placeholder abstract describing ongoing research work in NEXORA Labs. Replace with actual accepted or working paper details.",
                "order": 1,
                "is_published": True,
            },
        )
        pub1.tags.set([tags_map["NLP"], tags_map["PyTorch"]])

        pub2, _ = Publication.objects.update_or_create(
            title="[Placeholder] Practical Threat Modeling Patterns for Student-Built SaaS Platforms",
            defaults={
                "authors": "NEXORA Secure & Systems (Placeholder Authors)",
                "venue": "NEXORA Technical Report Series (Placeholder)",
                "year": 2025,
                "status": Publication.Status.ACCEPTED,
                "division": divisions["nexora-secure"],
                "abstract": "Placeholder technical report summarizing repeatable security patterns for small engineering teams.",
                "order": 2,
                "is_published": True,
            },
        )
        pub2.tags.set([tags_map["AppSec"], tags_map["SaaS"]])

        pub3, _ = Publication.objects.update_or_create(
            title="[Placeholder] Evaluating Automated Schema Drift Detection in Small-Scale ETL",
            defaults={
                "authors": "NEXORA Systems & Labs (Placeholder Authors)",
                "venue": "Ongoing Internal Study",
                "year": 2026,
                "status": Publication.Status.ONGOING,
                "division": divisions["nexora-labs"],
                "abstract": "Placeholder summary of an ongoing benchmark comparing lightweight schema validation tools.",
                "order": 3,
                "is_published": True,
            },
        )
        pub3.tags.set([tags_map["ETL"], tags_map["Python"]])

        # 9. Team Members (clearly marked placeholders)
        founder, _ = TeamMember.objects.update_or_create(
            name="Placeholder Founder Profile",
            defaults={
                "role": "Co-Founder & Engineering Lead (Placeholder)",
                "bio": "Placeholder founder bio. Replace with real NEXORA co-founder profile, photo, and links in the admin panel.",
                "division": divisions["nexora-systems"],
                "is_founder": True,
                "order": 1,
                "is_published": True,
            },
        )
        TeamMember.objects.update_or_create(
            name="Placeholder Research Lead",
            defaults={
                "role": "Co-Founder & Head of Research (Placeholder)",
                "bio": "Placeholder research lead profile. Update via NEXORA Admin.",
                "division": divisions["nexora-labs"],
                "is_founder": True,
                "order": 2,
                "is_published": True,
            },
        )
        TeamMember.objects.update_or_create(
            name="Placeholder Security Engineer",
            defaults={
                "role": "Security Researcher (Placeholder)",
                "bio": "Placeholder team member profile for NEXORA Secure.",
                "division": divisions["nexora-secure"],
                "is_founder": False,
                "order": 3,
                "is_published": True,
            },
        )

        # 10. Insights (Categories + Articles)
        cat_eng, _ = Category.objects.update_or_create(
            slug="engineering",
            defaults={"name": "Engineering", "description": "Software architecture, ETL, and systems design.", "order": 1},
        )
        cat_res, _ = Category.objects.update_or_create(
            slug="research",
            defaults={"name": "Research", "description": "Notes from NEXORA Labs and scientific exploration.", "order": 2},
        )

        insight1, _ = Insight.objects.update_or_create(
            slug="building-nexora-global-innovation-company",
            defaults={
                "title": "[Placeholder] Why We Started NEXORA: Research, Engineering & Ventures for the World",
                "author": founder,
                "category": cat_eng,
                "excerpt": "Placeholder introduction to NEXORA's dual model of delivering client engineering and building independent products.",
                "body": (
                    "<p><strong>Placeholder Article:</strong> NEXORA was founded on a simple conviction—ambitious "
                    "builders can do rigorous research, reliable engineering, and "
                    "venture creation under one roof, serving clients globally.</p>"
                    "<h2>Client Services Meets Product Building</h2>"
                    "<p>Replace this placeholder article with your real launch story via NEXORA Admin.</p>"
                ),
                "published_at": timezone.now() - timedelta(days=3),
                "is_published": True,
            },
        )
        insight1.tags.set([tags_map["SaaS"], tags_map["Django"]])

        insight2, _ = Insight.objects.update_or_create(
            slug="reproducible-ml-experiments-notes-placeholder",
            defaults={
                "title": "[Placeholder] Field Notes on Reproducible ML Experiments in Small Labs",
                "author": founder,
                "category": cat_res,
                "excerpt": "Placeholder engineering and research checklist for keeping experiments verifiable and tidy.",
                "body": (
                    "<p><strong>Placeholder Article:</strong> Reproducibility starts with disciplined dataset "
                    "versioning, deterministic seeds, and transparent evaluation logs.</p>"
                ),
                "published_at": timezone.now() - timedelta(days=1),
                "is_published": True,
            },
        )
        insight2.tags.set([tags_map["PyTorch"], tags_map["Python"]])

        # 11. Job Openings
        JobOpening.objects.update_or_create(
            slug="software-engineering-intern-placeholder",
            defaults={
                "title": "[Placeholder] Software Engineering Intern (Python / Django)",
                "department": "NEXORA Systems",
                "job_type": JobOpening.JobType.INTERNSHIP,
                "location": "Remote / Hybrid",
                "description": "<p>[Placeholder] Work alongside our engineering team on backend APIs, data pipelines, and internal SaaS products.</p>",
                "requirements": "<ul><li>Solid Python fundamentals</li><li>Curiosity for clean web architecture and testing</li></ul>",
                "apply_email": "careers@nexora.example",
                "is_open": True,
                "deadline": timezone.localdate() + timedelta(days=30),
                "order": 1,
                "is_published": True,
            },
        )
        JobOpening.objects.update_or_create(
            slug="research-fellow-ai-ml-placeholder",
            defaults={
                "title": "[Placeholder] Undergraduate Research Fellow — AI / ML",
                "department": "NEXORA Labs",
                "job_type": JobOpening.JobType.PART_TIME,
                "location": "Remote",
                "description": "<p>[Placeholder] Collaborate with NEXORA Labs on applied machine learning experiments and literature synthesis.</p>",
                "requirements": "<ul><li>Familiarity with PyTorch or scikit-learn</li><li>Strong academic writing interest</li></ul>",
                "apply_email": "research@nexora.example",
                "is_open": True,
                "deadline": timezone.localdate() + timedelta(days=45),
                "order": 2,
                "is_published": True,
            },
        )

        # 12. FAQs & Partners
        FAQ.objects.update_or_create(
            question="Does NEXORA work on both client projects and its own products?",
            defaults={
                "answer": "Yes. Through NEXORA Labs, Systems, Secure, and Ventures, we partner with clients on engineering, research, and security engagements while simultaneously building our own SaaS and R&D products.",
                "category": "General",
                "order": 1,
                "is_published": True,
            },
        )
        FAQ.objects.update_or_create(
            question="How can researchers or founders collaborate with NEXORA?",
            defaults={
                "answer": "Use the Contact form and select 'Research collaboration' or 'Partnership'—our Labs or Ventures team will follow up directly.",
                "category": "Collaboration",
                "order": 2,
                "is_published": True,
            },
        )
        Partner.objects.update_or_create(
            name="Placeholder Academic / Community Partner",
            defaults={"website_url": "https://example.org", "order": 1, "is_published": True},
        )

        # 13. Sample ContactMessage & Subscriber (only if empty)
        if not ContactMessage.objects.exists():
            ContactMessage.objects.create(
                name="Sample Inquiry (Placeholder)",
                email="sample.sender@example.org",
                subject=ContactMessage.Subject.PROJECT,
                message="[Placeholder] Sample inbound message to verify the NEXORA Admin inbox workflow.",
                status=ContactMessage.Status.NEW,
            )
        if not NewsletterSubscriber.objects.exists():
            NewsletterSubscriber.objects.create(
                email="subscriber.placeholder@example.org",
                is_confirmed=True,
            )

        self.stdout.write(self.style.SUCCESS("Seeded NEXORA core data and placeholder records."))

        # 14. Optional interactive superuser creation prompt
        if not options["no_input"]:
            User = get_user_model()
            if not User.objects.filter(is_superuser=True).exists():
                self.stdout.write("\nNo superuser found.")
                create_now = input("Create an admin superuser now? [y/N]: ").strip().lower()
                if create_now in {"y", "yes"}:
                    username = input("Username [admin]: ").strip() or "admin"
                    email = input("Email [admin@nexora.example]: ").strip() or "admin@nexora.example"
                    password = getpass("Password: ")
                    if password:
                        User.objects.create_superuser(username=username, email=email, password=password)
                        self.stdout.write(self.style.SUCCESS(f"Superuser '{username}' created."))
                    else:
                        self.stdout.write(self.style.WARNING("Skipped superuser creation (empty password)."))
