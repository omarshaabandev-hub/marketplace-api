from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.catalog.models import Product
from apps.vendors.models import Vendor

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def customer():
    return User.objects.create_user(
        email="customer@example.com",
        password="test-password",
        role=User.Role.CUSTOMER,
    )


@pytest.fixture
def approved_vendor():
    owner = User.objects.create_user(
        email="approved-vendor@example.com",
        password="test-password",
        role=User.Role.VENDOR,
    )
    vendor = Vendor.objects.create(
        owner=owner,
        store_name="Approved Store",
        slug="approved-store",
        status=Vendor.Status.APPROVED,
    )
    return vendor


@pytest.fixture
def unapproved_vendor():
    owner = User.objects.create_user(
        email="pending-vendor@example.com",
        password="test-password",
        role=User.Role.VENDOR,
    )
    return Vendor.objects.create(
        owner=owner,
        store_name="Pending Store",
        slug="pending-store",
        status=Vendor.Status.PENDING,
    )


@pytest.fixture
def product(approved_vendor):
    return Product.objects.create(
        vendor=approved_vendor,
        name="Test Product",
        slug="test-product",
        price=Decimal("12.50"),
        stock=5,
    )


@pytest.fixture
def draft_product(approved_vendor):
    return Product.objects.create(
        vendor=approved_vendor,
        name="Draft Product",
        slug="draft-product",
        price=Decimal("15.00"),
        stock=3,
        status=Product.Status.DRAFT,
    )


@pytest.fixture
def product_from_unapproved_vendor(unapproved_vendor):
    return Product.objects.create(
        vendor=unapproved_vendor,
        name="Unapproved Vendor Product",
        slug="unapproved-vendor-product",
        price=Decimal("20.00"),
        stock=2,
        status=Product.Status.ACTIVE,
    )
