"""
Root URL configuration for the Task Manager API.

API versioning is handled via path prefixes:
  /api/v1/auth/   — authentication endpoints
  /api/v1/tasks/  — task CRUD endpoints
  /swagger/       — Swagger UI
  /redoc/         — ReDoc UI
  /admin/         — Django admin
"""

from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import RedirectView
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

# ── Swagger schema view ────────────────────────────────────────────────────
schema_view = get_schema_view(
    openapi.Info(
        title="Task Manager API",
        default_version="v1",
        description=(
            "A production-ready REST API with JWT authentication, "
            "role-based access control, and full Task CRUD operations.\n\n"
            "**How to authenticate:**\n"
            "1. POST `/api/v1/auth/login/` to receive `access` and `refresh` tokens.\n"
            "2. Click the **Authorize** button and enter: `Bearer <access_token>`\n"
            "3. All protected endpoints are now accessible."
        ),
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="admin@example.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    # ── Redirect root to Swagger docs ──────────────────────────────────────
    path("", RedirectView.as_view(url="/swagger/", permanent=False)),

    # ── Django admin ───────────────────────────────────────────────────────
    path("admin/", admin.site.urls),

    # ── API v1 ─────────────────────────────────────────────────────────────
    path("api/v1/auth/", include("accounts.urls", namespace="accounts")),
    path("api/v1/tasks/", include("tasks.urls", namespace="tasks")),

    # ── API documentation ──────────────────────────────────────────────────
    re_path(
        r"^swagger(?P<format>\.json|\.yaml)$",
        schema_view.without_ui(cache_timeout=0),
        name="schema-json",
    ),
    path(
        "swagger/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    path(
        "redoc/",
        schema_view.with_ui("redoc", cache_timeout=0),
        name="schema-redoc",
    ),
]
