"""
Task model for the Task Manager API.

Each Task belongs to exactly one user (created_by).
Admins can see all tasks; regular users can only see their own.

Fields
------
title       : Short task headline (required)
description : Detailed task body (optional)
status      : pending | in_progress | completed | cancelled
priority    : low | medium | high | urgent
due_date    : Optional deadline
created_by  : FK → User (who owns the task)
created_at  : Auto timestamp
updated_at  : Auto timestamp
"""

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Task(models.Model):
    """A single task owned by a user."""

    class Status(models.TextChoices):
        PENDING     = "pending",     _("Pending")
        IN_PROGRESS = "in_progress", _("In Progress")
        COMPLETED   = "completed",   _("Completed")
        CANCELLED   = "cancelled",   _("Cancelled")

    class Priority(models.TextChoices):
        LOW    = "low",    _("Low")
        MEDIUM = "medium", _("Medium")
        HIGH   = "high",   _("High")
        URGENT = "urgent", _("Urgent")

    title = models.CharField(
        max_length=255,
        help_text=_("Short, descriptive title for the task."),
    )
    description = models.TextField(
        blank=True,
        default="",
        help_text=_("Full description or notes for the task."),
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
        db_index=True,
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        help_text=_("Optional deadline for the task (YYYY-MM-DD)."),
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
        help_text=_("The user who owns this task."),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "tasks_task"
        verbose_name = _("Task")
        verbose_name_plural = _("Tasks")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["created_by", "status"]),
            models.Index(fields=["created_by", "priority"]),
        ]

    def __str__(self) -> str:
        return f"[{self.priority.upper()}] {self.title} — {self.status}"
