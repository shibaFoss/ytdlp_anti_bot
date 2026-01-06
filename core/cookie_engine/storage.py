"""
Encrypted cookie storage and management.
"""

import json
import time
from typing import Optional, List, Dict, Any
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os


class EncryptedCookieStorage:
    """Encrypted storage for cookies with TTL management."""
    
    def __init__(self, storage_dir: Path, encryption_key: Optional[bytes] = None):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        if encryption_key:
            self.cipher = Fernet(encryption_key)
        else:
            # Generate key from password or use default
            key = self._generate_key()
            self.cipher = Fernet(key)
    
    def _generate_key(self) -> bytes:
        """Generate encryption key."""
        # In production, this should use a secure key management system
        password = os.environ.get('COOKIE_ENCRYPTION_KEY', 'default-key-change-in-production')
        password_bytes = password.encode()
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'cookieflow_salt_2024',
            iterations=100000,
            backend=default_backend()
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password_bytes))
        return key
    
    def save_cookies(self, domain: str, cookies: List[Dict[str, Any]], 
                    ttl_days: int = 7):
        """Save encrypted cookies to disk."""
        cookie_data = {
            'domain': domain,
            'cookies': cookies,
            'created_at': time.time(),
            'expires_at': time.time() + (ttl_days * 86400),
            'ttl_days': ttl_days,
        }
        
        # Encrypt data
        json_data = json.dumps(cookie_data)
        encrypted_data = self.cipher.encrypt(json_data.encode())
        
        # Save to file
        filename = self._get_filename(domain)
        filepath = self.storage_dir / filename
        
        with open(filepath, 'wb') as f:
            f.write(encrypted_data)
    
    def load_cookies(self, domain: str) -> Optional[List[Dict[str, Any]]]:
        """Load and decrypt cookies from disk."""
        filename = self._get_filename(domain)
        filepath = self.storage_dir / filename
        
        if not filepath.exists():
            return None
        
        try:
            # Read encrypted data
            with open(filepath, 'rb') as f:
                encrypted_data = f.read()
            
            # Decrypt
            decrypted_data = self.cipher.decrypt(encrypted_data)
            cookie_data = json.loads(decrypted_data.decode())
            
            # Check expiry
            if time.time() > cookie_data.get('expires_at', 0):
                # Expired, delete file
                filepath.unlink()
                return None
            
            return cookie_data.get('cookies', [])
        
        except Exception as e:
            print(f"Error loading cookies: {e}")
            return None
    
    def delete_cookies(self, domain: str):
        """Delete cookies for a domain."""
        filename = self._get_filename(domain)
        filepath = self.storage_dir / filename
        
        if filepath.exists():
            filepath.unlink()
    
    def list_domains(self) -> List[str]:
        """List all domains with stored cookies."""
        domains = []
        
        for filepath in self.storage_dir.glob('*.cookie'):
            domain = filepath.stem.replace('_', '.')
            domains.append(domain)
        
        return domains
    
    def cleanup_expired(self):
        """Remove expired cookie files."""
        current_time = time.time()
        
        for filepath in self.storage_dir.glob('*.cookie'):
            try:
                with open(filepath, 'rb') as f:
                    encrypted_data = f.read()
                
                decrypted_data = self.cipher.decrypt(encrypted_data)
                cookie_data = json.loads(decrypted_data.decode())
                
                if current_time > cookie_data.get('expires_at', 0):
                    filepath.unlink()
            
            except Exception:
                # If we can't decrypt, assume expired and delete
                filepath.unlink()
    
    def _get_filename(self, domain: str) -> str:
        """Get filename for domain."""
        # Replace dots with underscores for filename
        safe_domain = domain.replace('.', '_')
        return f"{safe_domain}.cookie"
    
    def get_cookie_info(self, domain: str) -> Optional[Dict[str, Any]]:
        """Get metadata about stored cookies."""
        filename = self._get_filename(domain)
        filepath = self.storage_dir / filename
        
        if not filepath.exists():
            return None
        
        try:
            with open(filepath, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = self.cipher.decrypt(encrypted_data)
            cookie_data = json.loads(decrypted_data.decode())
            
            return {
                'domain': cookie_data.get('domain'),
                'created_at': cookie_data.get('created_at'),
                'expires_at': cookie_data.get('expires_at'),
                'ttl_days': cookie_data.get('ttl_days'),
                'cookie_count': len(cookie_data.get('cookies', [])),
            }
        
        except Exception:
            return None

