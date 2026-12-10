from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from PIL import Image, UnidentifiedImageError

MAX_VENDOR_LOGO_SIZE = 5 * 1024 * 1024
MAX_VENDOR_LOGO_PIXELS = 20_000_000
ALLOWED_VENDOR_LOGO_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_vendor_logo(uploaded_file):
    if uploaded_file.size > MAX_VENDOR_LOGO_SIZE:
        raise ValidationError(_("Logo file size must not exceed 5 MB."))

    try:
        image = Image.open(uploaded_file)
        if image.format not in ALLOWED_VENDOR_LOGO_FORMATS:
            raise ValidationError(_("Logo must be a JPEG, PNG, or WebP image."))
        if image.width * image.height > MAX_VENDOR_LOGO_PIXELS:
            raise ValidationError(_("Logo dimensions must not exceed 20 megapixels."))
        image.verify()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValidationError(_("Upload a valid JPEG, PNG, or WebP image.")) from exc
    finally:
        uploaded_file.seek(0)
