"""
Custom DRF permission classes for the tasks app.

IsAdminRole       — Allows access only to users with role == 'admin'
IsOwnerOrAdmin    — Allows access to the object owner OR any admin
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminRole(BasePermission):
    """
    Grants access only to users whose `role` field is 'admin'.

    Different from `is_staff` / `is_superuser` — this is purely
    based on our application-level role field.
    """

    message = "Access restricted to administrators only."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_admin_role
        )


class IsOwnerOrAdmin(BasePermission):
    """
    Object-level permission.

    - Admin users can access any object.
    - Regular users can access only objects they own (created_by == request.user).
    """

    message = "You do not have permission to access this resource."

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        # Admins can do anything
        if request.user.is_admin_role:
            return True

        # Owners have full access to their own tasks
        return obj.created_by == request.user
