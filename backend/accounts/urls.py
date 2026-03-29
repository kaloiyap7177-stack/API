"""
URL patterns for the accounts app.

All routes live under /api/v1/auth/ (defined in taskmanager/urls.py).

Endpoints
---------
POST  register/         — Create a new user
POST  login/            — Obtain JWT tokens
POST  token/refresh/    — Rotate refresh token
POST  logout/           — Blacklist refresh token
GET   me/               — Current user profile
"""

from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    # Auth
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/",    views.LoginView.as_view(),    name="login"),
    path("logout/",   views.LogoutView.as_view(),   name="logout"),

    # Token management
    path("token/refresh/", views.TokenRefreshView.as_view(), name="token-refresh"),

    # Profile
    path("me/", views.MeView.as_view(), name="me"),
]
