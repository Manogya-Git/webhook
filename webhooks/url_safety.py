import ipaddress
import socket
from urllib.parse import urlparse

from django.conf import settings


class UnsafeURL(Exception):
    pass


def check_url(url):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise UnsafeURL("Only http and https URLs are allowed.")
    if not parsed.hostname:
        raise UnsafeURL("URL has no host.")

    # local testing only: set ALLOW_PRIVATE_WEBHOOK_URLS = False in production
    if getattr(settings, "ALLOW_PRIVATE_WEBHOOK_URLS", False):
        return

    try:
        infos = socket.getaddrinfo(parsed.hostname, parsed.port or 80)
    except socket.gaierror:
        raise UnsafeURL("Host cannot be resolved.")

    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            raise UnsafeURL("URL points to a private or internal address.")