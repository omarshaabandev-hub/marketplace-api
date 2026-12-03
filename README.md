# Marketplace API

A REST API for a multi-vendor marketplace, built with Django and Django REST Framework. It provides email-based authentication, role-aware access, and a vendor onboarding workflow with administrative review.

## Features

- Custom user model with email login and `ADMIN`, `VENDOR`, and `CUSTOMER` roles
- JWT access and refresh tokens, refresh-token rotation, and logout blacklisting
- User registration, profile management, password change, and password reset
- Vendor application, owner-managed store details, and admin approval or rejection
- Public directory and detail endpoints for approved stores
- Separate service layer for vendor workflow logic
- PostgreSQL support with SQLite as the default fallback
- Environment-based settings, OpenAPI schema support, filtering, and CORS dependencies

## Technology

Python 3.12–3.14 · Django 6 · Django REST Framework · SimpleJWT · PostgreSQL · Poetry · pytest · Ruff

## Getting started

### Requirements

- Python 3.12 or newer (below 3.15)
- [Poetry](https://python-poetry.org/)
- PostgreSQL 16 for the Docker Compose database, or use the default SQLite database

### Install and configure

```bash
git clone https://github.com/omarshaabandev-hub/marketplace-api.git
cd marketplace-api
poetry install
cp .env.example .env
```

Edit `.env` and set a strong `SECRET_KEY`. To use PostgreSQL, set `DATABASE_URL` to your database connection URL and make sure the database is running. To start the included PostgreSQL service:

```bash
export POSTGRES_PASSWORD='your-local-database-password'
docker compose up -d db
```

Then apply migrations, create an administrator, and start Django:

```bash
poetry run python manage.py migrate
poetry run python manage.py createsuperuser
poetry run python manage.py runserver
```

The API is available at `http://127.0.0.1:8000/api/v1/`; the Django admin is at `/admin/`. If `DATABASE_URL` is omitted, the project uses `db.sqlite3` in the repository directory.

## Configuration

Settings are loaded from `.env` when the file exists. The local settings module is used by default when running the development server; production deployments should use `config.settings.production` and provide the corresponding environment variables.

| Variable | Purpose | Example |
| --- | --- | --- |
| `SECRET_KEY` | Django signing key | Generate a unique, secret value |
| `DEBUG` | Enables Django debug mode | `True` locally |
| `ALLOWED_HOSTS` | Comma-separated allowed host names | `127.0.0.1,localhost` |
| `DATABASE_URL` | Database connection; defaults to SQLite | `postgres://postgres:password@localhost:5432/marketplace_db` |
| `POSTGRES_PASSWORD` | Password used by the Compose PostgreSQL container | Set in your shell before `docker compose up` |
| `SMTP_HOST`, `SMTP_PORT` | SMTP server settings for production email | `smtp.example.com`, `587` |
| `SMTP_USERNAME`, `SMTP_PASSWORD` | SMTP credentials | Your mail provider credentials |
| `SMTP_USE_TLS`, `SMTP_USE_SSL` | Enable SMTP transport security | `True` / `False` |
| `DEFAULT_FROM_EMAIL` | Sender address for outgoing email | `no-reply@example.com` |

In development, password reset emails are printed to the console. Production settings use SMTP. Keep secrets out of source control and disable `DEBUG` in production.

## API overview

All application endpoints are under `/api/v1/`. Protected endpoints accept a JWT access token in the header:

```http
Authorization: Bearer <access-token>
```

### Authentication and users

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `POST` | `/users/register/` | Public | Create a customer account |
| `POST` | `/users/login/` | Public | Obtain access and refresh tokens |
| `POST` | `/users/token/refresh/` | Public | Refresh an access token |
| `POST` | `/users/logout/` | Authenticated | Blacklist a refresh token |
| `GET`, `PATCH` | `/users/me/` | Authenticated | Read or update the current profile |
| `POST` | `/users/password/change/` | Authenticated | Change the current password |
| `POST` | `/users/password/reset/` | Public | Request password reset instructions |
| `POST` | `/users/password/reset/confirm/` | Public | Set a new password using the reset token |

Access tokens expire after 60 minutes and refresh tokens after one day. Registration does not allow clients to assign their own role.

### Vendors

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/vendors/` | Public | List approved stores |
| `GET` | `/vendors/<slug>/` | Public | Retrieve an approved store |
| `POST` | `/vendors/apply/` | Authenticated | Apply to open a store |
| `GET`, `PUT`, `PATCH` | `/vendors/me/` | Store owner | View or update the owner's store |
| `POST` | `/vendors/<id>/review/` | Admin | Approve or reject an application |

Vendor applications move through `PENDING`, `APPROVED`, and `REJECTED` states. Review requests use an `action` value of `approve` or `reject`; invalid state transitions return `409 Conflict`.

## Development

Run the test suite and code checks with:

```bash
poetry run pytest
poetry run ruff check .
poetry run ruff format --check .
```

To format files, run `poetry run ruff format .`. Install the repository's pre-commit hooks with `poetry run pre-commit install`.

## Project layout

```text
config/             Django settings, URL configuration, ASGI and WSGI entry points
  settings/         Shared, local, and production settings
apps/users/         Custom user model, authentication, profile and password flows
apps/vendors/       Vendor model, onboarding, review workflow and store endpoints
```

## Current scope

The API currently implements user authentication and vendor onboarding/store discovery. Product catalogs, carts, orders, and payments are not part of the current implementation.

## License

No license is currently specified. Add a `LICENSE` file before redistributing this project under specific terms.
