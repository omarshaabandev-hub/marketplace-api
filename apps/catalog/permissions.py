from django.contrib.auth import get_user_model
from rest_framework.permissions import BasePermission

from apps.vendors.models import Vendor

User = get_user_model()


class IsProductVendorOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return bool(
            request.user
            and request.user.is_authenticated
            and obj.vendor.owner_id == request.user.id
        )


class IsApprovedVendor(BasePermission):
    message = "Only approved vendors can create products."

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        return (
            user.role == User.Role.VENDOR
            and Vendor.objects.filter(
                owner=user,
                status=Vendor.Status.APPROVED,
            ).exists()
        )
