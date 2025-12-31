"""
Centralized logging module for the bulk email sender.
"""
import logging
import os
from datetime import datetime
from typing import Optional


class EmailLogger:
    """Centralized logger for email sending operations."""
    
    def __init__(self, log_file: str = "logs/send.log"):
        """Initialize the logger.
        
        Args:
            log_file: Path to the log file
        """
        self.log_file = log_file
        
        # Create logs directory if it doesn't exist
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        # Configure logger
        self.logger = logging.getLogger('bulk_emailer')
        self.logger.setLevel(logging.INFO)
        
        # Avoid adding duplicate handlers
        if not self.logger.handlers:
            # File handler
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.INFO)
            
            # Console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            # Format
            formatter = logging.Formatter(
                '[%(asctime)s] %(levelname)s → %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def sent(self, email: str, template: str, lead_name: Optional[str] = None) -> None:
        """Log a successful email send.
        
        Args:
            email: Recipient email address
            template: Template name used
            lead_name: Name of the lead (optional)
        """
        name_part = f" ({lead_name})" if lead_name else ""
        self.logger.info(f"SENT → {email}{name_part} [template: {template}]")
    
    def skipped(self, email: str, reason: str) -> None:
        """Log a skipped email.
        
        Args:
            email: Email address that was skipped
            reason: Reason for skipping
        """
        self.logger.info(f"SKIPPED → {email} [reason: {reason}]")
    
    def bounced(self, email: str) -> None:
        """Log a bounced email.
        
        Args:
            email: Email address that bounced
        """
        self.logger.warning(f"BOUNCED → {email}")
    
    def error(self, email: str, error_msg: str) -> None:
        """Log an error during email sending.
        
        Args:
            email: Email address where error occurred
            error_msg: Error message
        """
        self.logger.error(f"ERROR → {email} [error: {error_msg}]")
    
    def info(self, message: str) -> None:
        """Log an informational message.
        
        Args:
            message: Message to log
        """
        self.logger.info(message)
    
    def warning(self, message: str) -> None:
        """Log a warning message.
        
        Args:
            message: Warning message to log
        """
        self.logger.warning(message)
    
    def daily_summary(self, sent_count: int, skipped_count: int, error_count: int) -> None:
        """Log daily sending summary.
        
        Args:
            sent_count: Number of emails sent
            skipped_count: Number of emails skipped
            error_count: Number of errors encountered
        """
        self.logger.info("=" * 60)
        self.logger.info(f"DAILY SUMMARY - {datetime.now().strftime('%Y-%m-%d')}")
        self.logger.info(f"  Sent:    {sent_count}")
        self.logger.info(f"  Skipped: {skipped_count}")
        self.logger.info(f"  Errors:  {error_count}")
        self.logger.info("=" * 60)
