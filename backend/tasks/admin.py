"""
Django admin registration for the tasks app.
"""

from django.contrib import admin
from django.utils.html import format_html

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display  = ("title", "created_by", "priority_badge", "status", "due_date", "created_at")
    list_filter   = ("status", "priority", "created_by")
    search_fields = ("title", "description", "created_by__username")
    ordering      = ("-created_at",)
    date_hierarchy = "created_at"

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("Task Details", {
            "fields": ("title", "description", "status", "priority", "due_date"),
        }),
        ("Ownership", {
            "fields": ("created_by",),
        }),
        ("Timestamps", {
            "classes": ("collapse",),
            "fields": ("created_at", "updated_at"),
        }),
    )

    PRIORITY_COLORS = {
        "low":    "#28a745",
        "medium": "#ffc107",
        "high":   "#fd7e14",
        "urgent": "#dc3545",
    }

    @admin.display(description="Priority")
    def priority_badge(self, obj):
        color = self.PRIORITY_COLORS.get(obj.priority, "#6c757d")
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;border-radius:4px;">{}</span>',
            color,
            obj.get_priority_display(),
        )
