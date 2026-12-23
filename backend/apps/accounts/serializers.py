from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import LoginHistory, User, UserSession


class UserSummarySerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone",
            "profile_photo",
            "preferred_location",
            "region",
            "latitude",
            "longitude",
            "farming_experience_years",
            "primary_crops",
            "bio",
            "is_active",
            "is_email_verified",
            "two_factor_enabled",
            "roles",
            "permissions",
            "created_at",
            "last_login",
        ]
        read_only_fields = ["id", "is_email_verified", "created_at", "last_login"]

    def get_roles(self, obj):
        return obj.get_role_codes()

    def get_permissions(self, obj):
        return obj.get_permission_codes()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(
        choices=[("farmer", "Farmer"), ("agricultural_expert", "Agricultural Expert")],
        default="farmer",
        required=False,
    )

    class Meta:
        model = User
        fields = [
            "email",
            "full_name",
            "phone",
            "preferred_location",
            "region",
            "farming_experience_years",
            "primary_crops",
            "password",
            "password_confirm",
            "role",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        validate_password(attrs["password"])
        return attrs

    def create(self, validated_data):
        role_code = validated_data.pop("role", "farmer")
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        import secrets

        user = User.objects.create_user(
            password=password,
            email_verification_token=secrets.token_urlsafe(32),
            **validated_data,
        )
        # Assign requested public role (never admin/super_admin on self-registration)
        from apps.rbac.models import Role, UserRoleAssignment

        role_obj = Role.objects.filter(code=role_code, is_active=True).first()
        if role_obj:
            UserRoleAssignment.objects.get_or_create(user=user, role=role_obj)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        password = attrs["password"]
        user = authenticate(username=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account has been deactivated.")
        attrs["user"] = user
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.check_password(attrs["current_password"]):
            raise serializers.ValidationError(
                {"current_password": "Current password is incorrect."}
            )
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError(
                {"new_password_confirm": "New passwords do not match."}
            )
        validate_password(attrs["new_password"], user=user)
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({"new_password_confirm": "Passwords do not match."})
        validate_password(attrs["new_password"])
        return attrs


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "full_name",
            "phone",
            "preferred_location",
            "region",
            "latitude",
            "longitude",
            "farming_experience_years",
            "primary_crops",
            "bio",
            "two_factor_enabled",
        ]


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = [
            "id",
            "email_attempted",
            "ip_address",
            "user_agent",
            "success",
            "failure_reason",
            "created_at",
        ]


class UserSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = [
            "id",
            "ip_address",
            "user_agent",
            "is_active",
            "last_activity_at",
            "revoked_at",
            "created_at",
        ]
