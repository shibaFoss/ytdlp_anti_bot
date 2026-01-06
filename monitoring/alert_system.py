"""
Real-time alert system for critical events.
"""

import logging
from typing import List, Callable, Optional
from enum import Enum


class AlertLevel(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertSystem:
    """Real-time alert system."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger('cookieflow.alerts')
        self.alert_handlers: List[Callable] = []
    
    def register_handler(self, handler: Callable):
        """Register an alert handler."""
        self.alert_handlers.append(handler)
    
    def send_alert(self, message: str, level: AlertLevel = AlertLevel.WARNING, 
                  context: Optional[dict] = None):
        """Send an alert."""
        alert_data = {
            'message': message,
            'level': level.value,
            'context': context or {},
        }
        
        # Log alert
        log_method = {
            AlertLevel.INFO: self.logger.info,
            AlertLevel.WARNING: self.logger.warning,
            AlertLevel.ERROR: self.logger.error,
            AlertLevel.CRITICAL: self.logger.critical,
        }.get(level, self.logger.warning)
        
        log_method(f"ALERT [{level.value.upper()}]: {message}", extra=context)
        
        # Call handlers
        for handler in self.alert_handlers:
            try:
                handler(alert_data)
            except Exception as e:
                self.logger.error(f"Alert handler failed: {e}")
    
    def alert_ban_detected(self, url: str, details: Optional[dict] = None):
        """Alert when ban is detected."""
        self.send_alert(
            f"Ban detected for URL: {url}",
            level=AlertLevel.CRITICAL,
            context={'url': url, 'details': details}
        )
    
    def alert_high_detection_risk(self, risk: float):
        """Alert when detection risk is high."""
        self.send_alert(
            f"High detection risk detected: {risk:.2f}",
            level=AlertLevel.WARNING,
            context={'risk': risk}
        )
    
    def alert_proxy_failure(self, proxy: str, error: str):
        """Alert when proxy fails."""
        self.send_alert(
            f"Proxy failure: {proxy} - {error}",
            level=AlertLevel.ERROR,
            context={'proxy': proxy, 'error': error}
        )

