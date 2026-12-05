import base64
import hashlib
import hmac
import json

from django.conf import settings


def b64e(data):
    return base64.urlsafe_b64encode(data).decode().rstrip('=')


def b64d(text):
    return base64.urlsafe_b64decode(text + '=' * (-len(text) % 4))


def _signature(body):
    return hmac.new(settings.HMAC_KEY.encode(), body.encode(), hashlib.sha256).digest()


def sign(payload):
    raw = json.dumps(payload, separators=(',', ':'), sort_keys=True).encode()
    body = b64e(raw)
    return body + '.' + b64e(_signature(body))


def verify(token):
    try:
        body, sig = token.split('.')
        if not hmac.compare_digest(b64d(sig), _signature(body)):
            return None
        return json.loads(b64d(body))
    except (ValueError, TypeError, AttributeError):
        return None