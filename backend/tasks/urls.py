"""
URL patterns for the tasks app.

Uses DRF's DefaultRouter to auto-generate all CRUD routes:

  GET    /api/v1/tasks/           — list
  POST   /api/v1/tasks/           — create
  GET    /api/v1/tasks/{id}/      — retrieve
  PUT    /api/v1/tasks/{id}/      — update
  PATCH  /api/v1/tasks/{id}/      — partial_update
  DELETE /api/v1/tasks/{id}/      — destroy
  GET    /api/v1/tasks/stats/     — stats (custom action)
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import TaskViewSet

app_name = "tasks"

router = DefaultRouter()
router.register(r"", TaskViewSet, basename="task")

urlpatterns = [
    path("", include(router.urls)),
]
