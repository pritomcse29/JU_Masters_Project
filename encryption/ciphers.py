import base64
import os

from django.conf import settings
from cryptography.exceptions import InvalidTag
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

ALGORITHMS = ('aes-gcm', 'chacha20', 'fernet')


class DecryptionError(Exception):
    pass


def _b64e(data):
    return base64.urlsafe_b64encode(data).decode()


def _b64d(text):
    return base64.urlsafe_b64decode(text.encode())


def encrypt(plaintext, algorithm='aes-gcm', key_version=None):
    if algorithm not in ALGORITHMS:
        raise ValueError('Unknown algorithm')

    version = key_version or settings.ENC_CURRENT_KEY_VERSION
    key_text = settings.ENC_KEYS[version]
    key = _b64d(key_text)
    data = plaintext.encode()
    nonce = ''

    if algorithm == 'aes-gcm':
        n = os.urandom(12)
        ciphertext = _b64e(AESGCM(key).encrypt(n, data, None))
        nonce = _b64e(n)
    elif algorithm == 'chacha20':
        n = os.urandom(12)
        ciphertext = _b64e(ChaCha20Poly1305(key).encrypt(n, data, None))
        nonce = _b64e(n)
    else:
        ciphertext = Fernet(key_text).encrypt(data).decode()

    return {
        'ciphertext': ciphertext,
        'nonce': nonce,
        'algorithm': algorithm,
        'key_version': version,
    }


def decrypt(record):
    algorithm = record['algorithm']
    try:
        key_text = settings.ENC_KEYS[record['key_version']]
        key = _b64d(key_text)

        if algorithm == 'fernet':
            return Fernet(key_text).decrypt(record['ciphertext'].encode()).decode()

        cipher = AESGCM(key) if algorithm == 'aes-gcm' else ChaCha20Poly1305(key)
        data = cipher.decrypt(_b64d(record['nonce']), _b64d(record['ciphertext']), None)
        return data.decode()
    except (InvalidTag, InvalidToken, ValueError, KeyError) as error:
        raise DecryptionError('Decryption failed') from error