"""
Structured Logger for Agentic Loop
Logs every step with timing, inputs, outputs, and errors
"""

import logging
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from config import Config

class StructuredLogger:
    """
    Structured logger for agentic loop
    Logs in JSON format for easy parsing
    """
    
    def __init__(self, log_path: str = None):
        self.log_path = log_path or Config.LOG_PATH
        
        # Ensure log directory exists
        log_dir = os.path.dirname(self.log_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Setup logger
        self.logger = logging.getLogger("agentic_loop")
        self.logger.setLevel(logging.INFO)
        
        # File handler
        file_handler = logging.FileHandler(self.log_path)
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Format as JSON
        formatter = logging.Formatter('%(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        # Prevent duplicate logs
        self.logger.propagate = False
    
    def log(self, level: str, message: str, **kwargs):
        """Log structured message"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "message": message,
            **kwargs
        }
        
        # Convert to JSON
        log_json = json.dumps(log_entry, default=str)
        
        if level.upper() == "ERROR":
            self.logger.error(log_json)
        elif level.upper() == "WARNING":
            self.logger.warning(log_json)
        elif level.upper() == "DEBUG":
            self.logger.debug(log_json)
        else:
            self.logger.info(log_json)
    
    def info(self, message: str, **kwargs):
        self.log("INFO", message, **kwargs)
    
    def error(self, message: str, **kwargs):
        self.log("ERROR", message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        self.log("WARNING", message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        self.log("DEBUG", message, **kwargs)

# Singleton
_logger = None

def get_logger() -> StructuredLogger:
    global _logger
    if _logger is None:
        _logger = StructuredLogger()
    return _logger