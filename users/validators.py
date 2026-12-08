from urllib.parse import urlparse

from django.core.exceptions import ValidationError


def validate_github_url(value):
    host = urlparse(value).netloc.lower()
    if host not in ("github.com", "www.github.com"):
        raise ValidationError("Ссылка должна вести на github.com")
