from rest_framework import permissions


class IsModer(permissions.BasePermission):
    """Проверка пользователя на модератора"""

    def has_permission(self, request, view):
        return request.user.is_staff


class IsOwner(permissions.BasePermission):
    """Проверка пользователя на владение объектом"""

    def has_object_permission(self, request, view, object):
        return object.owner == request.user
