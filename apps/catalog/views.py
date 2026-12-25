from rest_framework import generics, permissions

from apps.catalog.permissions import IsApprovedVendor, IsProductVendorOwner
from apps.vendors.models import Vendor

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]


class ProductListCreateView(generics.ListCreateAPIView):
    serializer_class = ProductSerializer

    def get_queryset(self):
        queryset = Product.objects.select_related("category", "vendor").filter(
            status=Product.Status.ACTIVE, vendor__status=Vendor.Status.APPROVED
        )
        category_id = self.request.query_params.get("category")
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        return queryset

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsApprovedVendor()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(vendor=self.request.user.vendor_profile)


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductSerializer
    lookup_field = "slug"

    def get_queryset(self):
        queryset = Product.objects.select_related("category", "vendor")

        if self.request.method in permissions.SAFE_METHODS:
            return queryset.filter(
                status=Product.Status.ACTIVE,
                vendor__status=Vendor.Status.APPROVED,
            )

        return queryset

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsProductVendorOwner()]
