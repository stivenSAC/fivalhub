from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Permite acceso solo al propietario del recurso privado."""

    def has_object_permission(self, request, view, obj) -> bool:
        owner = getattr(obj, "owner", None) or getattr(obj, "user", None)
        return owner is not None and owner == request.user
