"""
Views for the accounts app.

Endpoints
---------
POST /api/v1/auth/register/         — Create new user account
POST /api/v1/auth/login/            — Obtain JWT access + refresh tokens
POST /api/v1/auth/token/refresh/    — Rotate refresh token
POST /api/v1/auth/logout/           — Blacklist refresh token (logout)
GET  /api/v1/auth/me/               — Current user profile
"""

from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.generics import CreateAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .serializers import (
    RegisterSerializer,
    UserSerializer,
    CustomTokenObtainPairSerializer,
)

User = get_user_model()

# ── Helpers ────────────────────────────────────────────────────────────────

def success_response(data=None, message="Success", status_code=status.HTTP_200_OK):
    """Return a standardised success envelope."""
    payload = {
        "success": True,
        "status_code": status_code,
        "message": message,
    }
    if data is not None:
        payload["data"] = data
    return Response(payload, status=status_code)


# ── Registration ───────────────────────────────────────────────────────────

class RegisterView(CreateAPIView):
    """
    Register a new user account.

    - Password is hashed automatically by Django.
    - Self-registration as 'admin' is blocked.
    - Returns 201 with user data (no token — user must login separately).
    """

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Register a new user",
        operation_description=(
            "Creates a new user account. The `role` field defaults to `user`. "
            "Self-registration as `admin` is not permitted via this endpoint."
        ),
        responses={
            201: openapi.Response("User created successfully"),
            400: openapi.Response("Validation errors"),
        },
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return success_response(
            data=UserSerializer(user).data,
            message="Account created successfully. You can now log in.",
            status_code=status.HTTP_201_CREATED,
        )


# ── Login (Token obtain) ───────────────────────────────────────────────────

class LoginView(TokenObtainPairView):
    """
    Authenticate a user and return JWT access + refresh tokens.

    The response includes:
      - access  : short-lived access token (default 1 hour)
      - refresh : long-lived refresh token (default 24 hours)
      - user    : basic profile data (id, username, email, role)
    """

    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Login — obtain JWT tokens",
        operation_description=(
            "Authenticate with username + password. "
            "Returns access and refresh tokens with embedded user role."
        ),
        responses={
            200: openapi.Response("Tokens returned"),
            401: openapi.Response("Invalid credentials"),
        },
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0]) from e

        data = serializer.validated_data
        return success_response(data=data, message="Login successful.")


# ── Token refresh ──────────────────────────────────────────────────────────

class TokenRefreshView(TokenRefreshView):
    """
    Rotate the refresh token and return a new access token.
    The old refresh token is blacklisted automatically.
    """

    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Refresh JWT access token",
        responses={
            200: openapi.Response("New access token"),
            401: openapi.Response("Invalid or expired refresh token"),
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


# ── Logout ─────────────────────────────────────────────────────────────────

class LogoutView(APIView):
    """
    Blacklist the supplied refresh token, effectively logging the user out.

    The client should also discard the access token locally.
    """

    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Logout — blacklist refresh token",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["refresh"],
            properties={
                "refresh": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="The refresh token to blacklist.",
                )
            },
        ),
        responses={
            200: openapi.Response("Logged out successfully"),
            400: openapi.Response("Invalid token"),
        },
    )
    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {
                    "success": False,
                    "status_code": 400,
                    "message": "`refresh` token is required.",
                    "errors": {},
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            return Response(
                {
                    "success": False,
                    "status_code": 400,
                    "message": "Token is invalid or already expired.",
                    "errors": {},
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return success_response(message="Logged out successfully.")


# ── Current user profile ───────────────────────────────────────────────────

class MeView(RetrieveAPIView):
    """
    Return the authenticated user's profile.

    Requires: Authorization: Bearer <access_token>
    """

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Get current user profile",
        responses={
            200: UserSerializer,
            401: openapi.Response("Not authenticated"),
        },
    )
    def get(self, request, *args, **kwargs):
        serializer = self.get_serializer(request.user)
        return success_response(data=serializer.data, message="User profile retrieved.")
