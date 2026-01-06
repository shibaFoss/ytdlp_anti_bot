"""
AES-256 encryption for sensitive data.
"""

from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os


class EncryptionManager:
    """AES-256 encryption manager."""
    
    def __init__(self, key: Optional[bytes] = None):
        if key:
            self.cipher = Fernet(key)
        else:
            # Generate key from environment or default
            key = self._generate_key()
            self.cipher = Fernet(key)
    
    def _generate_key(self) -> bytes:
        """Generate encryption key."""
        password = os.environ.get('ENCRYPTION_KEY', 'default-key-change-in-production')
        password_bytes = password.encode()
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'cookieflow_encryption_salt',
            iterations=100000,
            backend=default_backend()
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password_bytes))
        return key
    
    def encrypt(self, data: bytes) -> bytes:
        """Encrypt data."""
        return self.cipher.encrypt(data)
    
    def decrypt(self, encrypted_data: bytes) -> bytes:
        """Decrypt data."""
        return self.cipher.decrypt(encrypted_data)

