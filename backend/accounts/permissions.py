from rest_framework.permissions import BasePermission

class IsAdminRole(BasePermission):
    message = "Only restaurant administrators can access this resource."
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and
                    (request.user.is_superuser or request.user.role == "ADMIN"))

class IsCustomerRole(BasePermission):
    message = "Customer account required."
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == "CUSTOMER")
