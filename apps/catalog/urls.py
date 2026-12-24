from django.urls import path

from .views import CategoryListCreateView, ProductDetailView, ProductListCreateView

app_name = "catalog"

urlpatterns = [
    path("categories/", CategoryListCreateView.as_view(), name="category-list"),
    path("products/", ProductListCreateView.as_view(), name="product-list"),
    path("products/<slug:slug>/", ProductDetailView.as_view(), name="product-detail"),
]
