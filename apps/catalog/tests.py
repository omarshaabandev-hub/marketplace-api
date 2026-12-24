from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from apps.catalog.models import Product
from apps.vendors.models import Vendor

User = get_user_model()

pytestmark = pytest.mark.django_db


@pytest.fixture
def product():
    owner = User.objects.create_user(
        email="owner@example.com",
        password="test-password",
    )
    vendor = Vendor.objects.create(
        owner=owner,
        store_name="Test Store",
        slug="test-store",
    )
    return Product.objects.create(
        vendor=vendor,
        name="Test Product",
        slug="test-product",
        price=Decimal("12.50"),
        stock=5,
    )


@pytest.fixture
def other_user():
    return User.objects.create_user(
        email="other@example.com",
        password="test-password",
    )


def test_product_owner_can_update_product(api_client, product):
    api_client.force_authenticate(user=product.vendor.owner)
    url = reverse("catalog:product-detail", kwargs={"slug": product.slug})

    response = api_client.patch(
        url,
        {"description": "Updated description"},
    )

    assert response.status_code == 200
    product.refresh_from_db()
    assert product.description == "Updated description"


def test_other_user_cannot_update_product(api_client, product, other_user):
    api_client.force_authenticate(user=other_user)
    url = reverse("catalog:product-detail", kwargs={"slug": product.slug})

    response = api_client.patch(
        url,
        {"description": "Unauthorized change"},
    )

    assert response.status_code == 403
    product.refresh_from_db()
    assert product.description == ""


def test_product_detail_is_public(api_client, product):
    url = reverse("catalog:product-detail", kwargs={"slug": product.slug})
    response = api_client.get(url)

    assert response.status_code == 200
    assert response.data["slug"] == product.slug
