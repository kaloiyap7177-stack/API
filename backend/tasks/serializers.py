"""
Serializers for the tasks app.

TaskSerializer        — Full task CRUD (create / update / retrieve)
TaskListSerializer    — Lightweight representation for list views
TaskStatsSerializer   — Read-only aggregate stats (used by admin)
"""

from django.contrib.auth import get_user_model

from rest_framework import serializers

from .models import Task

User = get_user_model()


class TaskOwnerSerializer(serializers.ModelSerializer):
    """Minimal read-only user info embedded in task responses."""

    class Meta:
        model = User
        fields = ["id", "username", "email", "role"]
        read_only_fields = fields


class TaskSerializer(serializers.ModelSerializer):
    """
    Full task serializer used for create, retrieve, and update.

    - `created_by` is set automatically from the request user.
    - `due_date` must be in YYYY-MM-DD format.
    - `status` and `priority` are validated against their enum choices.
    """

    created_by = TaskOwnerSerializer(read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "due_date",
            "created_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "created_at", "updated_at"]

    # ── Field-level validation ─────────────────────────────────────────────

    def validate_title(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Title cannot be blank.")
        if len(value) < 3:
            raise serializers.ValidationError(
                "Title must be at least 3 characters long."
            )
        return value

    def validate_due_date(self, value):
        if value is None:
            return value
        from django.utils import timezone
        today = timezone.now().date()
        if value < today:
            raise serializers.ValidationError(
                "Due date cannot be in the past."
            )
        return value

    # ── Object creation ────────────────────────────────────────────────────

    def create(self, validated_data):
        """Attach the request user as task owner."""
        user = self.context["request"].user
        return Task.objects.create(created_by=user, **validated_data)


class TaskListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for list views.
    Excludes the description and nested user object to reduce payload size.
    """

    owner_username = serializers.CharField(source="created_by.username", read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "status",
            "priority",
            "due_date",
            "owner_username",
            "created_at",
        ]
        read_only_fields = fields
