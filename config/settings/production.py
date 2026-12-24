from .base import *  # noqa: F403, F405

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env("SMTP_HOST", default="localhost")  # noqa: F405
EMAIL_PORT = env.int("SMTP_PORT", default=25)  # noqa: F405
EMAIL_HOST_USER = env("SMTP_USERNAME", default="")  # noqa: F405
EMAIL_HOST_PASSWORD = env("SMTP_PASSWORD", default="")  # noqa: F405
EMAIL_USE_TLS = env.bool("SMTP_USE_TLS", default=False)  # noqa: F405
EMAIL_USE_SSL = env.bool("SMTP_USE_SSL", default=False)  # noqa: F405
