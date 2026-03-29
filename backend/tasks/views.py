"""
Views for the tasks app.

TaskViewSet   — Full CRUD for tasks with role-based queryset filtering.

Admin  → sees ALL tasks across all users.
User   → sees ONLY their own tasks.

Endpoints (via router)
----------------------
GET    /api/v1/tasks/           — List tasks
POST   /api/v1/tasks/           — Create a task
GET    /api/v1/tasks/{id}/      — Retrieve a task
PUT    /api/v1/tasks/{id}/      — Full update
PATCH  /api/v1/tasks/{id}/      — Partial update
DELETE /api/v1/tasks/{id}/      — Delete a task
GET    /api/v1/tasks/stats/     — Task statistics (admin optional)
"""

from django.db.models import Count, Q

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Task
from .serializers import TaskSerializer, TaskListSerializer
from .permissions import IsOwnerOrAdmin, IsAdminRole


# ── Helpers ────────────────────────────────────────────────────────────────

def success_response(data=None, message="Success", status_code=status.HTTP_200_OK):
    payload = {
        "success": True,
        "status_code": status_code,
        "message": message,
    }
    if data is not None:
        payload["data"] = data
    return Response(payload, status=status_code)


# ── ViewSet ────────────────────────────────────────────────────────────────

class TaskViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for Tasks.

    Role behaviour:
    - Admin: queryset = Task.objects.all()
    - User:  queryset = Task.objects.filter(created_by=request.user)

    Object-level permissions are enforced by IsOwnerOrAdmin.
    """

    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = Task.objects.select_related("created_by")

        if user.is_admin_role:
            qs = qs.all()
        else:
            qs = qs.filter(created_by=user)

        # ── Optional query-param filters ───────────────────────────────────
        status_filter   = self.request.query_params.get("status")
        priority_filter = self.request.query_params.get("priority")
        search          = self.request.query_params.get("search")

        if status_filter:
            qs = qs.filter(status=status_filter)
        if priority_filter:
            qs = qs.filter(priority=priority_filter)
        if search:
            qs = qs.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )

        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return TaskListSerializer
        return TaskSerializer

    # ── List ───────────────────────────────────────────────────────────────

    @swagger_auto_schema(
        operation_summary="List tasks",
        operation_description=(
            "Returns a paginated list of tasks.\n\n"
            "**Admin**: sees all tasks.\n"
            "**User**: sees only their own tasks.\n\n"
            "**Filters** (query params): `status`, `priority`, `search`"
        ),
        manual_parameters=[
            openapi.Parameter("status",   openapi.IN_QUERY, type=openapi.TYPE_STRING,
                              enum=["pending", "in_progress", "completed", "cancelled"]),
            openapi.Parameter("priority", openapi.IN_QUERY, type=openapi.TYPE_STRING,
                              enum=["low", "medium", "high", "urgent"]),
            openapi.Parameter("search",   openapi.IN_QUERY, type=openapi.TYPE_STRING,
                              description="Search title or description"),
        ],
    )
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data, message="Tasks retrieved successfully.")

    # ── Create ─────────────────────────────────────────────────────────────

    @swagger_auto_schema(
        operation_summary="Create a new task",
        responses={
            201: TaskSerializer,
            400: openapi.Response("Validation error"),
            401: openapi.Response("Unauthorised"),
        },
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = serializer.save()
        return success_response(
            data=TaskSerializer(task, context={"request": request}).data,
            message="Task created successfully.",
            status_code=status.HTTP_201_CREATED,
        )

    # ── Retrieve ───────────────────────────────────────────────────────────

    @swagger_auto_schema(operation_summary="Retrieve a task by ID")
    def retrieve(self, request, *args, **kwargs):
        task = self.get_object()
        serializer = self.get_serializer(task)
        return success_response(data=serializer.data, message="Task retrieved.")

    # ── Update (PUT) ───────────────────────────────────────────────────────

    @swagger_auto_schema(operation_summary="Full task update (PUT)")
    def update(self, request, *args, **kwargs):
        kwargs["partial"] = False
        return self._perform_update(request, *args, **kwargs)

    # ── Partial update (PATCH) ─────────────────────────────────────────────

    @swagger_auto_schema(operation_summary="Partial task update (PATCH)")
    def partial_update(self, request, *args, **kwargs):
        kwargs["partial"] = True
        return self._perform_update(request, *args, **kwargs)

    def _perform_update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        task = self.get_object()
        serializer = self.get_serializer(task, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(
            data=TaskSerializer(task, context={"request": request}).data,
            message="Task updated successfully.",
        )

    # ── Delete ─────────────────────────────────────────────────────────────

    @swagger_auto_schema(operation_summary="Delete a task")
    def destroy(self, request, *args, **kwargs):
        task = self.get_object()
        task_id = task.id
        task.delete()
        return success_response(
            data={"deleted_id": task_id},
            message="Task deleted successfully.",
        )

    # ── Stats (admin extra action) ─────────────────────────────────────────

    @swagger_auto_schema(
        operation_summary="Task statistics",
        operation_description="Returns aggregate task counts grouped by status and priority.",
    )
    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        """
        Aggregate stats for the authenticated user's tasks
        (or all tasks for admins).
        """
        qs = self.get_queryset()

        status_counts = (
            qs.values("status")
              .annotate(count=Count("id"))
              .order_by("status")
        )
        priority_counts = (
            qs.values("priority")
              .annotate(count=Count("id"))
              .order_by("priority")
        )

        data = {
            "total": qs.count(),
            "by_status": {row["status"]: row["count"] for row in status_counts},
            "by_priority": {row["priority"]: row["count"] for row in priority_counts},
        }
        return success_response(data=data, message="Task statistics retrieved.")
