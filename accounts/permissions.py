from rest_framework.permissions import BasePermission

class IsOrgAdmin(BasePermission):
    message = "Only organization admins can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "ORG_ADMIN"
        )
