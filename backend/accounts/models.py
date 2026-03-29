"""
Custom User model for the Task Manager application.

Extends Django's AbstractUser to add:
  - role       : admin | user (role-based access control)
  - bio        : optional profile bio
  - avatar_url : optional profile picture URL

Using AUTH_USER_MODEL = 'accounts.User' throughout the project
ensures every foreign-key to a user uses this model.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User model.

    Roles
    -----
    ADMIN: can read/write/delete any task in the system.
    USER : can only read/write/delete their own tasks.
    """

    class Role(models.TextChoices):
        ADMIN = "admin", _("Admin")
        USER = "user", _("User")

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.USER,
        help_text=_("Designates the permissions role of this user."),
    )
    bio = models.TextField(
        blank=True,
        default="",
        help_text=_("A short bio for the user profile."),
    )
    avatar_url = models.URLField(
        blank=True,
        default="",
        help_text=_("URL to the user's avatar image."),
    )

    # Required because we're using a custom user model
    EMAIL_FIELD = "email"
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        db_table = "accounts_user"
        verbose_name = _("User")
        verbose_name_plural = _("Users")
        ordering = ["-date_joined"]

    def __str__(self) -> str:
        return f"{self.username} ({self.get_role_display()})"

    # ── Convenience helpers ────────────────────────────────────────────────

    @property
    def is_admin_role(self) -> bool:
        """True if this user holds the Admin role."""
        return self.role == self.Role.ADMIN

    @property
    def full_name(self) -> str:
        return self.get_full_name() or self.username
