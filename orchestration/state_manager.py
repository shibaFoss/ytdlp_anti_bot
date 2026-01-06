"""
Persistent state management across rotations.
"""

import json
import time
import sys
from typing import Optional, Dict, Any
from pathlib import Path

# Handle both relative and absolute imports
try:
    from ..utils.encryption_manager import EncryptionManager
except ImportError:
    # Absolute imports for when running as script
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from utils.encryption_manager import EncryptionManager


class StateManager:
    """Manage persistent state across IP rotations."""
    
    def __init__(self, state_file: Path, encryption_key: Optional[bytes] = None):
        self.state_file = Path(state_file)
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.encryption = EncryptionManager(encryption_key) if encryption_key else None
        self.state: Dict[str, Any] = {}
        self.load_state()
    
    def load_state(self):
        """Load state from disk."""
        if not self.state_file.exists():
            self.state = {}
            return
        
        try:
            with open(self.state_file, 'r') as f:
                data = f.read()
            
            if self.encryption:
                data_bytes = data.encode('latin-1')  # Recover binary from string
                decrypted = self.encryption.decrypt(data_bytes)
                self.state = json.loads(decrypted.decode())
            else:
                self.state = json.loads(data)
        
        except Exception as e:
            print(f"Error loading state: {e}")
            self.state = {}
    
    def save_state(self):
        """Save state to disk."""
        try:
            data = json.dumps(self.state, indent=2)
            
            if self.encryption:
                encrypted = self.encryption.encrypt(data.encode())
                data = encrypted.decode('latin-1')  # Store binary as string
            
            with open(self.state_file, 'w') as f:
                f.write(data)
        
        except Exception as e:
            print(f"Error saving state: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get state value."""
        return self.state.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set state value."""
        self.state[key] = value
        self.save_state()
    
    def update(self, updates: Dict[str, Any]):
        """Update multiple state values."""
        self.state.update(updates)
        self.save_state()
    
    def delete(self, key: str):
        """Delete state value."""
        if key in self.state:
            del self.state[key]
            self.save_state()

