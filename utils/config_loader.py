"""
Configuration loader for YAML/JSON files.
"""

import yaml
import json
from typing import Dict, Any
from pathlib import Path


class ConfigLoader:
    """Load configuration from YAML or JSON files."""
    
    @staticmethod
    def load_yaml(filepath: Path) -> Dict[str, Any]:
        """Load YAML configuration."""
        with open(filepath, 'r') as f:
            return yaml.safe_load(f) or {}
    
    @staticmethod
    def load_json(filepath: Path) -> Dict[str, Any]:
        """Load JSON configuration."""
        with open(filepath, 'r') as f:
            return json.load(f)
    
    @staticmethod
    def load_config(filepath: Path) -> Dict[str, Any]:
        """Load configuration from YAML or JSON."""
        filepath = Path(filepath)
        
        if filepath.suffix in ['.yaml', '.yml']:
            return ConfigLoader.load_yaml(filepath)
        elif filepath.suffix == '.json':
            return ConfigLoader.load_json(filepath)
        else:
            raise ValueError(f"Unsupported config file format: {filepath.suffix}")

