"""
Serializers for the accounts app.

Serializers
-----------
RegisterSerializer          — validates & creates a new user account
UserSerializer              — read-only user profile representation
CustomTokenObtainPairSerializer — extends JWT payload with role + username
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


# ── Registration ───────────────────────────────────────────────────────────

class RegisterSerializer(serializers.ModelSerializer):
    """
    Handles new user registration.

    Validates:
      - username uniqueness
      - email uniqueness
      - password strength (Django validators)
      - password confirmation match
    """

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={"input_type": "password"},
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        label="Confirm password",
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "password2",
            "role",
        ]
        read_only_fields = ["id"]
        extra_kwargs = {
            "email": {"required": True},
            "first_name": {"required": False},
            "last_name": {"required": False},
            # role defaults to 'user'; only expose for transparency
            "role": {"required": False},
        }

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password2"):
            raise serializers.ValidationError(
                {"password": "Passwords do not match."}
            )
        return attrs

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )
        return value.lower()

    def validate_role(self, value):
        """
        Prevent self-promotion to admin via the public register endpoint.
        Admin accounts must be created through the Django admin panel or
        a dedicated internal endpoint.
        """
        if value == User.Role.ADMIN:
            raise serializers.ValidationError(
                "You cannot self-register as an admin."
            )
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
            role=validated_data.get("role", User.Role.USER),
        )
        return user


# ── User profile ───────────────────────────────────────────────────────────

class UserSerializer(serializers.ModelSerializer):
    """
    Read-only representation of a user.
    Returned from /api/v1/auth/me/ and embedded in task responses.
    """

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "bio",
            "avatar_url",
            "date_joined",
            "last_login",
        ]
        read_only_fields = fields


# ── JWT claims ─────────────────────────────────────────────────────────────

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Extends the JWT payload with additional claims:
      - username
      - email
      - role

    These extra claims are embedded directly in the encoded token so
    the frontend can decode them without an extra /me/ round-trip.
    """

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Custom claims
        token["username"] = user.username
        token["email"] = user.email
        token["role"] = user.role

        return token

    def validate(self, attrs):
        data = super().validate(attrs)

        # Append user metadata to the login response body
        data["user"] = {
            "id": self.user.id,
            "username": self.user.username,
            "email": self.user.email,
            "role": self.user.role,
            "full_name": self.user.full_name,
        }
        return data
