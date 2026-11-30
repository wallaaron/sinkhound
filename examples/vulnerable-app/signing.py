from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

_private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
public_key = _private_key.public_key()


def sign_webhook(payload: bytes) -> bytes:
    return _private_key.sign(payload, padding.PKCS1v15(), hashes.SHA256())


def encrypt_for_partner(partner_public_key, data: bytes) -> bytes:
    return partner_public_key.encrypt(data, padding.PKCS1v15())
