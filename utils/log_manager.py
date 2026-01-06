"""
Structured logging with rotation.
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional


class LogManager:
    """Structured logging manager with rotation."""
    
    def __init__(self, log_dir: Path, log_level: int = logging.INFO):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_level = log_level
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """Setup logger with file and console handlers."""
        logger = logging.getLogger('cookieflow')
        logger.setLevel(self.log_level)
        
        # Remove existing handlers
        logger.handlers.clear()
        
        # File handler with rotation
        log_file = self.log_dir / 'cookieflow.log'
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(self.log_level)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(self.log_level)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    def get_logger(self) -> logging.Logger:
        """Get logger instance."""
        return self.logger

