from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from lms.models import Role
from lms.utils.payload import build_context
from lms.utils.token_verification import encode_access_token

User = get_user_model()

COOKIE_OPTS = {
    "httponly": True,
    "samesite": "Lax",
    "secure": settings.SESSION_COOKIE_SECURE,
    "path": "/",
}


def _set_auth_cookies(response, user, token: str):
    max_age = settings.JWT_ACCESS_MINUTES * 60
    response.set_cookie("access_token", token, max_age=max_age, **COOKIE_OPTS)
    response.set_cookie("user_name", user.user_name, max_age=max_age, **COOKIE_OPTS)
    response.set_cookie("user_id", str(user.pk), max_age=max_age, **COOKIE_OPTS)
    response.set_cookie("role", user.role, max_age=max_age, **COOKIE_OPTS)


def _clear_auth_cookies(response):
    for key in ("access_token", "user_name", "user_id", "role"):
        response.delete_cookie(key, path="/")


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        user_name = request.data.get("user_name")
        password = request.data.get("password")
        if not user_name or not password:
            return Response(
                {"detail": "user_name and password are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = authenticate(request, username=user_name, password=password)
        if not user:
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        token = encode_access_token(user.pk, user.role)
        ctx = build_context(user)
        body = {
            "token": token,
            "user_id": ctx.user_id,
            "user_name": ctx.user_name,
            "role": ctx.role,
        }
        response = Response(body, status=status.HTTP_200_OK)
        _set_auth_cookies(response, user, token)
        return response


class LogoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        response = Response({"detail": "logged out"}, status=status.HTTP_200_OK)
        _clear_auth_cookies(response)
        return response


class MeView(APIView):
    def get(self, request):
        u = request.user
        return Response(
            {
                "user_id": u.pk,
                "user_name": u.user_name,
                "role": u.role,
            }
        )
