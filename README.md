# NEXORA — Corporate Website & Admin Panel

**Tagline:** *"Building What's Next."*  
**Positioning:** Independent, student-founded innovation company based in Bangladesh operating across research, engineering, security, and venture building — delivering client services and building in-house products.

---

## Architecture & Domain Apps

- `apps.core` — `SiteSettings` (singleton + audit history), `Value`, `Partner`, `FAQ`, `Tag`, `NewsletterSubscriber`, RBAC setup (`setup_roles`), demo seeding (`seed_demo`)
- `apps.divisions` — Operating divisions (`NEXORA Labs`, `NEXORA Systems`, `NEXORA Secure`, `NEXORA Ventures`)
- `apps.services` — Client service offerings per division
- `apps.products` — In-house products & screenshot galleries (`Product` + audit history)
- `apps.projects` — Engineering, research & security case studies + galleries (`Project` + audit history)
- `apps.research` — Filterable academic & technical publications (`Publication` + audit history)
- `apps.team` — Founders & division team directory
- `apps.insights` — Editorial blog, categories, tags, search & pagination (`Insight` + audit history)
- `apps.careers` — Filterable job & fellowship openings
- `apps.contact` — Honeypot + IP rate-limited contact form, email notification, & admin inbox

---

## Local Development Setup

### 1. Python Environment (Python 3.12)
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Environment Variables
```bash
cp .env.example .env
# Generate a strong SECRET_KEY and paste into .env:
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

### 3. Database, Roles & Seed Data
```bash
python manage.py migrate
python manage.py seed_demo
```
`seed_demo` creates the four RBAC groups (`Super Admin`, `Content Editor`, `HR`, `Support`), seeds NEXORA's core divisions/values, populates clearly labeled `[Placeholder]` content, and prompts to create an admin superuser (pass `--no-input` to skip the prompt).

### 4. Rebuilding Tailwind CSS (Standalone CLI, no Node runtime required)
Download the Tailwind v3.4.17 standalone binary for your OS into `./bin/tailwindcss`, then run:
```bash
./bin/tailwindcss -i static/src/input.css -o static/css/main.css --minify
```

### 5. Run the Server
```bash
python manage.py runserver
```
- Public site: `http://127.0.0.1:8000/`
- Admin panel: `http://127.0.0.1:8000/admin/` (configurable via `ADMIN_URL` in `.env`)

---

## Testing & Deployment Checks

```bash
pytest
python manage.py check --deploy
```

---

## Docker Production Deployment

1. Copy `.env.example` to `.env` and set `DEBUG=False`, a strong `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `ADMIN_URL`, and SMTP credentials.
2. Start PostgreSQL + Gunicorn web container:
```bash
docker compose up --build -d
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py seed_demo --no-input
```

---

## Environment Variables Reference

| Variable | Description | Default / Example |
|---|---|---|
| `DEBUG` | Enable debug mode (`False` in prod) | `False` |
| `SECRET_KEY` | Django cryptographic secret key | *(required)* |
| `ALLOWED_HOSTS` | Comma-separated hostnames | `nexora.com.bd,www.nexora.com.bd` |
| `SITE_URL` | Canonical base URL for `robots.txt` / SEO | `https://nexora.com.bd` |
| `DATABASE_URL` | SQLite or PostgreSQL connection string | `sqlite:///db.sqlite3` |
| `ADMIN_URL` | Custom admin path | `admin/` (e.g. `nexora-admin/`) |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated HTTPS origins | `https://nexora.com.bd` |
| `SECURE_SSL_REDIRECT` | Redirect HTTP to HTTPS when `DEBUG=False` | `True` |
| `EMAIL_BACKEND` | Django email backend | `django.core.mail.backends.smtp.EmailBackend` |
| `EMAIL_HOST` / `PORT` / `USE_TLS` / `USER` / `PASSWORD` | SMTP credentials | — |
| `DEFAULT_FROM_EMAIL` | Sender address | `NEXORA <noreply@nexora.example>` |
| `CONTACT_NOTIFICATION_EMAIL` | Fallback inbox notification recipient | `hello@nexora.example` |
| `CACHE_URL` | Optional cache backend (e.g. Redis) | `LocMemCache` |
