import pytest
from django.urls import reverse

from apps.catalog.models import Product

pytestmark = pytest.mark.django_db


def product_payload(slug):
    return {
        "name": "New Product",
        "slug": slug,
        "description": "A test product",
        "price": "12.50",
        "stock": 5,
    }


def test_approved_vendor_can_create_product(api_client, approved_vendor):
    api_client.force_authenticate(user=approved_vendor.owner)

    response = api_client.post(
        reverse("catalog:product-list"),
        product_payload("new-product"),
    )

    assert response.status_code == 201
    product = Product.objects.get(slug="new-product")
    assert product.vendor == approved_vendor


def test_customer_cannot_create_product(api_client, customer):
    api_client.force_authenticate(user=customer)

    response = api_client.post(
        reverse("catalog:product-list"),
        product_payload("customer-product"),
    )

    assert response.status_code == 403
    assert not Product.objects.filter(slug="customer-product").exists()


def test_unapproved_vendor_cannot_create_product(api_client, unapproved_vendor):
    api_client.force_authenticate(user=unapproved_vendor.owner)

    response = api_client.post(
        reverse("catalog:product-list"),
        product_payload("unapproved-product"),
    )

    assert response.status_code == 403
    assert not Product.objects.filter(slug="unapproved-product").exists()


def test_public_product_list_hides_draft_and_unapproved_vendor_products(
    api_client,
    product,
    draft_product,
    product_from_unapproved_vendor,
):
    response = api_client.get(reverse("catalog:product-list"))

    assert response.status_code == 200
    slugs = {item["slug"] for item in response.data}

    assert product.slug in slugs
    assert draft_product.slug not in slugs
    assert product_from_unapproved_vendor.slug not in slugs


@pytest.mark.parametrize(
    "hidden_product_fixture",
    ["draft_product", "product_from_unapproved_vendor"],
)
def test_public_product_detail_hides_non_public_products(
    request,
    api_client,
    hidden_product_fixture,
):
    hidden_product = request.getfixturevalue(hidden_product_fixture)

    response = api_client.get(
        reverse("catalog:product-detail", kwargs={"slug": hidden_product.slug})
    )

    assert response.status_code == 404


def test_product_owner_can_update_draft(api_client, draft_product):
    api_client.force_authenticate(user=draft_product.vendor.owner)

    response = api_client.patch(
        reverse("catalog:product-detail", kwargs={"slug": draft_product.slug}),
        {"description": "Updated draft"},
    )

    assert response.status_code == 200
    draft_product.refresh_from_db()
    assert draft_product.description == "Updated draft"


def test_product_owner_can_update_active_product(api_client, product):
    api_client.force_authenticate(user=product.vendor.owner)

    response = api_client.patch(
        reverse("catalog:product-detail", kwargs={"slug": product.slug}),
        {"description": "Updated description"},
    )

    assert response.status_code == 200
    product.refresh_from_db()
    assert product.description == "Updated description"


def test_other_user_cannot_update_product(api_client, product, customer):
    api_client.force_authenticate(user=customer)

    response = api_client.patch(
        reverse("catalog:product-detail", kwargs={"slug": product.slug}),
        {"description": "Unauthorized change"},
    )

    assert response.status_code == 403
    product.refresh_from_db()
    assert product.description == ""
