import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from apps.catalog.models import Category

User = get_user_model()

pytestmark = pytest.mark.django_db


def test_category_list_is_public(api_client):
    category = Category.objects.create(
        name="Books",
        slug="books",
    )

    url = reverse("catalog:category-list")
    response = api_client.get(url)

    assert response.status_code == 200
    assert any(item["id"] == category.id for item in response.data)


def test_admin_can_create_category(api_client):
    admin = User.objects.create_superuser(
        email="admin@example.com",
        password="test-password",
    )
    api_client.force_authenticate(user=admin)

    response = api_client.post(
        reverse("catalog:category-list"),
        {"name": "Books", "slug": "books"},
    )

    assert response.status_code == 201
    assert Category.objects.filter(slug="books").exists()


def test_customer_cannot_create_category(api_client, customer):
    api_client.force_authenticate(user=customer)

    response = api_client.post(
        reverse("catalog:category-list"),
        {"name": "Books", "slug": "books"},
    )

    assert response.status_code == 403
    assert not Category.objects.filter(slug="books").exists()
