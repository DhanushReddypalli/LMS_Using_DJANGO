"""Role-based access helpers."""

from rest_framework import permissions

from lms.models import Role


class IsRole(permissions.BasePermission):
    allowed_roles: tuple[str, ...] = ()

    def has_permission(self, request, view):
        u = request.user
        if not u or not u.is_authenticated:
            return False
        return getattr(u, "role", None) in self.allowed_roles


class IsAdmin(IsRole):
    allowed_roles = (Role.ADMIN,)


class IsTrainer(IsRole):
    allowed_roles = (Role.TRAINER,)


class IsStudent(IsRole):
    allowed_roles = (Role.STUDENT,)


class IsAdminOrTrainer(IsRole):
    allowed_roles = (Role.ADMIN, Role.TRAINER)
