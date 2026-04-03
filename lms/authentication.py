from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from lms.utils.token_verification import decode_access_token

User = get_user_model()


class CookieJWTAuthentication(BaseAuthentication):
    """Reads JWT from `access_token` HTTP-only cookie."""

    def authenticate(self, request):
        token = request.COOKIES.get("access_token")
        if not token:
            return None
        try:
            data = decode_access_token(token)
        except Exception as exc:
            raise AuthenticationFailed("Invalid or expired token") from exc
        uid = data.get("user_id")
        if not uid:
            raise AuthenticationFailed("Token missing user_id")
        try:
            user = User.objects.get(pk=uid)
        except User.DoesNotExist as exc:
            raise AuthenticationFailed("User not found") from exc
        if not user.is_active:
            raise AuthenticationFailed("User inactive")
        return (user, None)
