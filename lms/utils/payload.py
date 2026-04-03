"""Initialize request context from authenticated user."""

from dataclasses import dataclass

from lms.models import User


@dataclass
class RequestContext:
    user_id: int
    user_name: str
    role: str


def build_context(user: User) -> RequestContext:
    return RequestContext(user_id=user.pk, user_name=user.user_name, role=user.role)
