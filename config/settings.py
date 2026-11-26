"""Django settings for NEXORA corporate website."""

from pathlib import Path
import sys

import environ
from django.urls import reverse_lazy

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, ["localhost", "127.0.0.1"]),
    ADMIN_URL=(str, "admin/"),
    SECURE_SSL_REDIRECT=(bool, True),
    EMAIL_PORT=(int, 587),
    EMAIL_USE_TLS=(bool, True),
    SITE_URL=(str, "http://127.0.0.1:8000"),
)

env_file = BASE_DIR / ".env"
if env_file.exists():
    environ.Env.read_env(env_file)

TESTING = "pytest" in sys.modules or "test" in sys.argv

SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")
SITE_URL = env("SITE_URL").rstrip("/")
ADMIN_URL = env("ADMIN_URL").strip("/") + "/"

INSTALLED_APPS = [
    # Admin UI (must precede django.contrib.admin)
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.simple_history",
    # Django core
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    # Third-party
    "django_ckeditor_5",
    "simple_history",
    "axes",
    # Domain apps
    "apps.core",
    "apps.divisions",
    "apps.services",
    "apps.products",
    "apps.research",
    "apps.projects",
    "apps.team",
    "apps.insights",
    "apps.careers",
    "apps.contact",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "simple_history.middleware.HistoryRequestMiddleware",
    # Must remain last
    "axes.middleware.AxesMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
}
if DATABASES["default"]["ENGINE"] != "django.db.backends.sqlite3":
    DATABASES["default"]["CONN_MAX_AGE"] = 60

CACHE_URL = env("CACHE_URL", default="")
if CACHE_URL:
    CACHES = {"default": env.cache("CACHE_URL")}
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "nexora-cache",
        }
    }

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Dhaka"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage.CompressedManifestStaticFilesStorage"
            if (not DEBUG and not TESTING)
            else "whitenoise.storage.CompressedStaticFilesStorage"
        ),
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
FORMS_URLFIELD_ASSUME_HTTPS = True

# CSRF & Production Security
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
REFERRER_POLICY = "strict-origin-when-cross-origin"

if not DEBUG:
    SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Email
EMAIL_BACKEND = env("EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", default="")
EMAIL_PORT = env("EMAIL_PORT")
EMAIL_USE_TLS = env("EMAIL_USE_TLS")
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="NEXORA <noreply@nexora.example>")
CONTACT_NOTIFICATION_EMAIL = env("CONTACT_NOTIFICATION_EMAIL", default="hello@nexora.example")

# Django Axes (Login Rate Limiting)
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = 1  # hours
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]
AXES_VERBOSE = False

# CKEditor 5
CKEDITOR_5_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"
CKEDITOR_5_CONFIGS = {
    "default": {
        "toolbar": [
            "heading", "|",
            "bold", "italic", "underline", "link", "blockQuote", "|",
            "bulletedList", "numberedList", "|",
            "insertTable", "codeBlock", "|",
            "undo", "redo",
        ],
    },
    "extends": {
        "toolbar": [
            "heading", "|",
            "bold", "italic", "underline", "strikethrough", "code", "|",
            "link", "blockQuote", "codeBlock", "|",
            "bulletedList", "numberedList", "todoList", "|",
            "imageUpload", "insertTable", "horizontalLine", "|",
            "undo", "redo",
        ],
    },
}

# Django Unfold Admin Theme
UNFOLD = {
    "SITE_TITLE": "NEXORA Admin",
    "SITE_HEADER": "NEXORA",
    "SITE_SUBHEADER": "Building What's Next.",
    "SITE_URL": "/",
    "SITE_SYMBOL": "auto_awesome",
    "SITE_LOGO": {
        "light": "/static/img/nexora-mark.svg",
        "dark": "/static/img/nexora-mark.svg",
    },
    "SITE_FAVICONS": [
        {
            "rel": "icon",
            "sizes": "32x32",
            "type": "image/svg+xml",
            "href": "/static/img/favicon.svg",
        },
    ],
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "DASHBOARD_CALLBACK": "config.dashboard.dashboard_callback",
    "COLORS": {
        "base": {
            "50": "248 250 252",
            "100": "241 245 249",
            "200": "226 232 240",
            "300": "203 213 225",
            "400": "148 163 184",
            "500": "100 116 139",
            "600": "71 85 105",
            "700": "51 65 85",
            "800": "15 23 42",
            "900": "10 15 30",
            "950": "7 9 19",
        },
        "primary": {
            "50": "238 242 255",
            "100": "224 231 255",
            "200": "199 210 254",
            "300": "165 180 252",
            "400": "129 140 248",
            "500": "99 102 241",
            "600": "79 70 229",
            "700": "67 56 202",
            "800": "55 48 163",
            "900": "49 46 129",
            "950": "30 27 75",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Overview",
                "separator": False,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                    },
                ],
            },
            {
                "title": "Organization",
                "separator": True,
                "items": [
                    {
                        "title": "Site Settings",
                        "icon": "tune",
                        "link": reverse_lazy("admin:core_sitesettings_changelist"),
                        "permission": lambda request: request.user.has_perm("core.view_sitesettings"),
                    },
                    {
                        "title": "Divisions",
                        "icon": "hub",
                        "link": reverse_lazy("admin:divisions_division_changelist"),
                        "permission": lambda request: request.user.has_perm("divisions.view_division"),
                    },
                    {
                        "title": "Core Values",
                        "icon": "verified",
                        "link": reverse_lazy("admin:core_value_changelist"),
                        "permission": lambda request: request.user.has_perm("core.view_value"),
                    },
                    {
                        "title": "Team Members",
                        "icon": "groups",
                        "link": reverse_lazy("admin:team_teammember_changelist"),
                        "permission": lambda request: request.user.has_perm("team.view_teammember"),
                    },
                    {
                        "title": "Partners & Affiliations",
                        "icon": "handshake",
                        "link": reverse_lazy("admin:core_partner_changelist"),
                        "permission": lambda request: request.user.has_perm("core.view_partner"),
                    },
                ],
            },
            {
                "title": "Services & Products",
                "separator": True,
                "items": [
                    {
                        "title": "Services",
                        "icon": "engineering",
                        "link": reverse_lazy("admin:services_service_changelist"),
                        "permission": lambda request: request.user.has_perm("services.view_service"),
                    },
                    {
                        "title": "Products & Ventures",
                        "icon": "deployed_code",
                        "link": reverse_lazy("admin:products_product_changelist"),
                        "permission": lambda request: request.user.has_perm("products.view_product"),
                    },
                    {
                        "title": "Projects & Case Studies",
                        "icon": "work",
                        "link": reverse_lazy("admin:projects_project_changelist"),
                        "permission": lambda request: request.user.has_perm("projects.view_project"),
                    },
                ],
            },
            {
                "title": "Research & Insights",
                "separator": True,
                "items": [
                    {
                        "title": "Publications",
                        "icon": "science",
                        "link": reverse_lazy("admin:research_publication_changelist"),
                        "permission": lambda request: request.user.has_perm("research.view_publication"),
                    },
                    {
                        "title": "Insights",
                        "icon": "article",
                        "link": reverse_lazy("admin:insights_insight_changelist"),
                        "permission": lambda request: request.user.has_perm("insights.view_insight"),
                    },
                    {
                        "title": "Categories",
                        "icon": "category",
                        "link": reverse_lazy("admin:insights_category_changelist"),
                        "permission": lambda request: request.user.has_perm("insights.view_category"),
                    },
                    {
                        "title": "Tags",
                        "icon": "sell",
                        "link": reverse_lazy("admin:core_tag_changelist"),
                        "permission": lambda request: request.user.has_perm("core.view_tag"),
                    },
                    {
                        "title": "FAQs",
                        "icon": "quiz",
                        "link": reverse_lazy("admin:core_faq_changelist"),
                        "permission": lambda request: request.user.has_perm("core.view_faq"),
                    },
                ],
            },
            {
                "title": "Careers & Inbox",
                "separator": True,
                "items": [
                    {
                        "title": "Job Openings",
                        "icon": "badge",
                        "link": reverse_lazy("admin:careers_jobopening_changelist"),
                        "permission": lambda request: request.user.has_perm("careers.view_jobopening"),
                    },
                    {
                        "title": "Contact Messages",
                        "icon": "mail",
                        "link": reverse_lazy("admin:contact_contactmessage_changelist"),
                        "permission": lambda request: request.user.has_perm("contact.view_contactmessage"),
                    },
                    {
                        "title": "Newsletter Subscribers",
                        "icon": "mark_email_read",
                        "link": reverse_lazy("admin:core_newslettersubscriber_changelist"),
                        "permission": lambda request: request.user.has_perm("core.view_newslettersubscriber"),
                    },
                ],
            },
            {
                "title": "Access Control",
                "separator": True,
                "items": [
                    {
                        "title": "Users",
                        "icon": "person",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                        "permission": lambda request: request.user.has_perm("auth.view_user"),
                    },
                    {
                        "title": "Groups & Roles",
                        "icon": "admin_panel_settings",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                        "permission": lambda request: request.user.has_perm("auth.view_group"),
                    },
                ],
            },
        ],
    },
}
