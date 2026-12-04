import base64

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.test import SimpleTestCase, override_settings

from .ciphers import ALGORITHMS, DecryptionError, decrypt, encrypt

KEY1 = base64.urlsafe_b64encode(b'a' * 32).decode()
KEY2 = base64.urlsafe_b64encode(b'b' * 32).decode()


@override_settings(ENC_KEYS={'v1': KEY1, 'v2': KEY2}, ENC_CURRENT_KEY_VERSION='v1')
class EncryptionTest(SimpleTestCase):
    PHONE = '01711111111'

    def test_roundtrip(self):
        for algo in ALGORITHMS:
            record = encrypt(self.PHONE, algo)
            self.assertEqual(decrypt(record), self.PHONE)

    def test_same_text_gives_different_ciphertext(self):
        for algo in ALGORITHMS:
            a = encrypt(self.PHONE, algo)
            b = encrypt(self.PHONE, algo)
            self.assertNotEqual(a['ciphertext'], b['ciphertext'])

    def test_tampered_ciphertext_rejected(self):
        for algo in ALGORITHMS:
            record = encrypt(self.PHONE, algo)
            raw = bytearray(base64.urlsafe_b64decode(record['ciphertext']))
            raw[-1] ^= 1
            record['ciphertext'] = base64.urlsafe_b64encode(bytes(raw)).decode()
            with self.assertRaises(DecryptionError):
                decrypt(record)

    def test_wrong_key_rejected(self):
        for algo in ALGORITHMS:
            record = encrypt(self.PHONE, algo, key_version='v1')
            record['key_version'] = 'v2'
            with self.assertRaises(DecryptionError):
                decrypt(record)

    def test_key_rotation_old_data_still_readable(self):
        old = encrypt(self.PHONE, 'aes-gcm')
        with self.settings(ENC_CURRENT_KEY_VERSION='v2'):
            new = encrypt(self.PHONE, 'aes-gcm')
            self.assertEqual(new['key_version'], 'v2')
            self.assertEqual(decrypt(old), self.PHONE)

    def test_nonce_reuse_leaks_information(self):
        key = base64.urlsafe_b64decode(KEY1)
        nonce = b'\x00' * 12
        p1 = b'PHONE:01711111111'
        p2 = b'PHONE:01822222222'
        c1 = AESGCM(key).encrypt(nonce, p1, None)[:len(p1)]
        c2 = AESGCM(key).encrypt(nonce, p2, None)[:len(p2)]
        xor_cipher = bytes(a ^ b for a, b in zip(c1, c2))
        xor_plain = bytes(a ^ b for a, b in zip(p1, p2))
        self.assertEqual(xor_cipher, xor_plain)