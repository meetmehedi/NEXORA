"""Export a static snapshot of NEXORA public pages for GitHub Pages."""

import os
import re
import shutil
import sys
from pathlib import Path

import django

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
OUTPUT_DIR = BASE_DIR / "docs"
BASE_PATH = os.getenv("PAGES_BASE_PATH", "/NEXORA").rstrip("/")


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    os.environ.setdefault("DEBUG", "True")
    os.environ.setdefault("SECRET_KEY", "static-export-placeholder-key-for-github-pages")
    os.environ.setdefault("ALLOWED_HOSTS", "testserver,localhost,127.0.0.1")
    os.environ.setdefault("DATABASE_URL", f"sqlite:///{BASE_DIR / 'db_pages.sqlite3'}")

    django.setup()

    from django.core.management import call_command
    from django.test import Client

    from apps.careers.models import JobOpening
    from apps.divisions.models import Division
    from apps.insights.models import Category, Insight
    from apps.products.models import Product
    from apps.projects.models import Project

    call_command("migrate", "--noinput", verbosity=0)
    call_command("seed_demo", "--no-input", verbosity=0)

    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Copy static assets
    shutil.copytree(BASE_DIR / "static", OUTPUT_DIR / "static")
    (OUTPUT_DIR / ".nojekyll").write_text("", encoding="utf-8")

    routes: list[str] = [
        "/",
        "/about/",
        "/divisions/",
        "/services/",
        "/products/",
        "/projects/",
        "/research/",
        "/team/",
        "/insights/",
        "/careers/",
        "/contact/",
        "/privacy/",
        "/terms/",
        "/sitemap.xml",
        "/robots.txt",
    ]

    for obj in Division.objects.published():
        routes.append(obj.get_absolute_url())
    for obj in Product.objects.published():
        routes.append(obj.get_absolute_url())
    for obj in Project.objects.published():
        routes.append(obj.get_absolute_url())
    for obj in Insight.objects.published():
        routes.append(obj.get_absolute_url())
    for obj in Category.objects.all():
        routes.append(obj.get_absolute_url())
    for obj in JobOpening.objects.published():
        routes.append(obj.get_absolute_url())

    client = Client()
    for route in routes:
        resp = client.get(route)
        if resp.status_code != 200:
            raise RuntimeError(f"Failed exporting {route}: HTTP {resp.status_code}")

        content = resp.content.decode("utf-8")

        # Rewrite root-relative href/src/action/hx-get/hx-post for GitHub Pages subpath
        if BASE_PATH:
            content = re.sub(
                r'(href|src|action|hx-get|hx-post)=["\']/(?!/)',
                rf'\1="{BASE_PATH}/',
                content,
            )

        if route == "/":
            target = OUTPUT_DIR / "index.html"
        elif route.endswith("/"):
            target = OUTPUT_DIR / route.strip("/") / "index.html"
        else:
            target = OUTPUT_DIR / route.lstrip("/")

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    # Export 404.html for GitHub Pages
    resp_404 = client.get("/non-existent-page-for-404/")
    content_404 = resp_404.content.decode("utf-8")
    if BASE_PATH:
        content_404 = re.sub(
            r'(href|src|action|hx-get|hx-post)=["\']/(?!/)',
            rf'\1="{BASE_PATH}/',
            content_404,
        )
    (OUTPUT_DIR / "404.html").write_text(content_404, encoding="utf-8")

    # Clean up temporary export DB
    tmp_db = BASE_DIR / "db_pages.sqlite3"
    if tmp_db.exists():
        tmp_db.unlink()

    print(f"Exported {len(routes) + 1} static pages to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
