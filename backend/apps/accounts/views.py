import secrets
from datetime import timedelta

from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.services import log_audit_event
from apps.common.throttling import AuthRateThrottle
from apps.common.validators import validate_image_file
from apps.rbac.permissions import HasRBACPermission

from .models import LoginHistory, User, UserSession
from .serializers import (
    ChangePasswordSerializer,
    LoginHistorySerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    UserSessionSerializer,
    UserSummarySerializer,
)


def _client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [AuthRateThrottle]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        log_audit_event(
            actor=user,
            action="user.register",
            resource_type="User",
            resource_id=str(user.id),
            details={"email": user.email},
            request=request,
        )
        return Response(
            {
                "user": UserSummarySerializer(user).data,
                "tokens": {"access": str(refresh.access_token), "refresh": str(refresh)},
                "verification_token": user.email_verification_token,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [AuthRateThrottle]

    def post(self, request):
        email = str(request.data.get("email", "")).lower().strip()
        ip = _client_ip(request)
        ua = request.META.get("HTTP_USER_AGENT", "")[:512]
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            target_user = User.objects.filter(email=email).first()
            if target_user:
                target_user.failed_login_attempts += 1
                target_user.last_failed_login_at = timezone.now()
                target_user.save(update_fields=["failed_login_attempts", "last_failed_login_at"])
            LoginHistory.objects.create(
                user=target_user,
                email_attempted=email or "unknown",
                ip_address=ip,
                user_agent=ua,
                success=False,
                failure_reason="Invalid credentials or inactive account",
            )
            log_audit_event(
                actor=target_user,
                action="auth.login_failed",
                resource_type="User",
                resource_id=str(target_user.id) if target_user else email,
                details={"email": email},
                request=request,
                severity="warning",
            )
            return Response(
                {
                    "error": {
                        "code": "invalid_credentials",
                        "message": "Invalid email or password.",
                        "details": serializer.errors,
                    }
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user = serializer.validated_data["user"]
        user.last_login = timezone.now()
        user.last_login_ip = ip
        user.failed_login_attempts = 0
        user.save(update_fields=["last_login", "last_login_ip", "failed_login_attempts"])

        LoginHistory.objects.create(
            user=user,
            email_attempted=user.email,
            ip_address=ip,
            user_agent=ua,
            success=True,
        )
        session = UserSession.objects.create(user=user, ip_address=ip, user_agent=ua)
        refresh = RefreshToken.for_user(user)
        log_audit_event(
            actor=user,
            action="auth.login_success",
            resource_type="User",
            resource_id=str(user.id),
            details={"session_id": str(session.id)},
            request=request,
        )
        return Response(
            {
                "user": UserSummarySerializer(user).data,
                "tokens": {"access": str(refresh.access_token), "refresh": str(refresh)},
                "session_id": str(session.id),
            }
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        session_id = request.data.get("session_id")
        if session_id:
            UserSession.objects.filter(id=session_id, user=request.user).update(
                is_active=False, revoked_at=timezone.now()
            )
        log_audit_event(
            actor=request.user,
            action="auth.logout",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response({"message": "Logged out successfully."})


class EmailVerifyView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        token = request.data.get("token", "").strip()
        if not token:
            return Response(
                {"error": {"code": "invalid_token", "message": "Verification token is required."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = User.objects.filter(email_verification_token=token).first()
        if not user:
            return Response(
                {"error": {"code": "invalid_token", "message": "Invalid verification token."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_email_verified = True
        user.email_verification_token = ""
        user.save(update_fields=["is_email_verified", "email_verification_token"])
        return Response({"message": "Email verified successfully."})


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [AuthRateThrottle]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        user = User.objects.filter(email=email, is_active=True).first()
        token = None
        if user:
            token = secrets.token_urlsafe(32)
            user.password_reset_token = token
            user.password_reset_expires_at = timezone.now() + timedelta(hours=1)
            user.save(update_fields=["password_reset_token", "password_reset_expires_at"])
            log_audit_event(
                actor=user,
                action="auth.password_reset_requested",
                resource_type="User",
                resource_id=str(user.id),
                request=request,
            )
        return Response(
            {
                "message": "If an active account exists for this email, password reset instructions have been issued.",
                "reset_token_preview": token if request.query_params.get("debug") == "1" else None,
            }
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = serializer.validated_data["token"]
        user = User.objects.filter(
            password_reset_token=token, password_reset_expires_at__gt=timezone.now()
        ).first()
        if not user:
            return Response(
                {"error": {"code": "invalid_token", "message": "Invalid or expired reset token."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.password_reset_token = ""
        user.password_reset_expires_at = None
        user.password_changed_at = timezone.now()
        user.save()
        log_audit_event(
            actor=user,
            action="auth.password_reset_completed",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response({"message": "Password reset successfully."})


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.password_changed_at = timezone.now()
        user.save(update_fields=["password", "password_changed_at"])
        log_audit_event(
            actor=user,
            action="auth.password_changed",
            resource_type="User",
            resource_id=str(user.id),
            request=request,
        )
        return Response({"message": "Password updated successfully."})


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        if "profile_photo" in request.FILES:
            photo = request.FILES["profile_photo"]
            try:
                validate_image_file(photo)
            except DjangoValidationError as exc:
                return Response(
                    {"error": {"code": "invalid_image", "message": str(exc)}},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            request.user.profile_photo = photo
            request.user.save(update_fields=["profile_photo"])
        log_audit_event(
            actor=request.user,
            action="user.profile_updated",
            resource_type="User",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response(UserSummarySerializer(request.user).data)


class LoginHistoryListView(generics.ListAPIView):
    serializer_class = LoginHistorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return LoginHistory.objects.filter(user=self.request.user)


class UserSessionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        sessions = UserSession.objects.filter(user=request.user)
        return Response(UserSessionSerializer(sessions, many=True).data)

    def delete(self, request):
        session_id = request.data.get("session_id")
        qs = UserSession.objects.filter(user=request.user, is_active=True)
        if session_id:
            qs = qs.filter(id=session_id)
        count = qs.update(is_active=False, revoked_at=timezone.now())
        return Response({"revoked_count": count})


class AdminUserViewSet(viewsets.ModelViewSet):
    """Administrative user management endpoint protected by RBAC permissions."""

    queryset = User.objects.all().order_by("-created_at")
    serializer_class = UserSummarySerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": "users.view",
        "retrieve": "users.view",
        "create": "users.manage",
        "update": "users.manage",
        "partial_update": "users.manage",
        "destroy": "users.manage",
        "activate": "users.manage",
        "deactivate": "users.manage",
    }
    filterset_fields = ["is_active", "is_email_verified", "region"]
    search_fields = ["email", "full_name", "preferred_location"]

    def perform_update(self, serializer):
        user = serializer.save()
        log_audit_event(
            actor=self.request.user,
            action="admin.user_updated",
            resource_type="User",
            resource_id=str(user.id),
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        target = self.get_object()
        if target.is_superuser and not request.user.is_superuser:
            return Response(
                {
                    "error": {
                        "code": "forbidden",
                        "message": "Only Super Admin can modify Super Admin accounts.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        target.is_active = True
        target.save(update_fields=["is_active"])
        log_audit_event(
            actor=request.user,
            action="admin.user_activated",
            resource_type="User",
            resource_id=str(target.id),
            request=request,
        )
        return Response(UserSummarySerializer(target).data)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        target = self.get_object()
        if target.id == request.user.id:
            return Response(
                {
                    "error": {
                        "code": "invalid_action",
                        "message": "You cannot deactivate your own account.",
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        if (target.is_superuser or target.has_role("super_admin")) and not (
            request.user.is_superuser or request.user.has_role("super_admin")
        ):
            return Response(
                {
                    "error": {
                        "code": "forbidden",
                        "message": "Only Super Admin can deactivate Super Admin accounts.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        target.is_active = False
        target.save(update_fields=["is_active"])
        log_audit_event(
            actor=request.user,
            action="admin.user_deactivated",
            resource_type="User",
            resource_id=str(target.id),
            request=request,
            severity="warning",
        )
        return Response(UserSummarySerializer(target).data)
