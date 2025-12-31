"""
Configuration module for bulk email sender.
Loads and validates environment variables.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""
    
    # Brevo Configuration
    BREVO_API_KEY: str = os.getenv('BREVO_API_KEY', '')
    FROM_EMAIL: str = os.getenv('FROM_EMAIL', '')
    FROM_NAME: str = os.getenv('FROM_NAME', 'Cold Outreach')
    REPLY_TO: str = os.getenv('REPLY_TO', '')
    
    # Sending Limits
    DAILY_SEND_LIMIT: int = int(os.getenv('DAILY_SEND_LIMIT', '50'))
    
    # Rate Limiting
    MIN_DELAY_SECONDS: int = int(os.getenv('MIN_DELAY_SECONDS', '2'))
    MAX_DELAY_SECONDS: int = int(os.getenv('MAX_DELAY_SECONDS', '6'))
    
    # Warm-up Settings
    WARMUP_MODE: bool = os.getenv('WARMUP_MODE', 'false').lower() == 'true'
    
    # File Paths
    LEADS_FILE: str = os.getenv('LEADS_FILE', 'leads/leads.csv')
    TEMPLATES_DIR: str = os.getenv('TEMPLATES_DIR', 'templates/')
    SELECTED_TEMPLATE: Optional[str] = os.getenv('SELECTED_TEMPLATE', None)  # Optional: specify a template
    SENT_LOG_FILE: str = os.getenv('SENT_LOG_FILE', 'logs/sent_emails.json')
    SUPPRESSION_FILE: str = os.getenv('SUPPRESSION_FILE', 'logs/suppression.json')
    LOG_FILE: str = os.getenv('LOG_FILE', 'logs/send.log')
    
    @classmethod
    def validate(cls) -> None:
        """Validate required configuration values."""
        errors = []
        
        if not cls.BREVO_API_KEY:
            errors.append("BREVO_API_KEY is required")
        
        if not cls.FROM_EMAIL:
            errors.append("FROM_EMAIL is required")
        
        if not cls.REPLY_TO:
            errors.append("REPLY_TO is required")
        
        if cls.MIN_DELAY_SECONDS >= cls.MAX_DELAY_SECONDS:
            errors.append("MIN_DELAY_SECONDS must be less than MAX_DELAY_SECONDS")
        
        if cls.DAILY_SEND_LIMIT <= 0:
            errors.append("DAILY_SEND_LIMIT must be greater than 0")
        
        if errors:
            raise ValueError(f"Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))
    
    @classmethod
    def display(cls) -> None:
        """Display current configuration (with masked secrets)."""
        print("=" * 60)
        print("CONFIGURATION")
        print("=" * 60)
        print(f"From Email:        {cls.FROM_EMAIL}")
        print(f"From Name:         {cls.FROM_NAME}")
        print(f"Reply To:          {cls.REPLY_TO}")
        print(f"Daily Limit:       {cls.DAILY_SEND_LIMIT}")
        print(f"Delay Range:       {cls.MIN_DELAY_SECONDS}-{cls.MAX_DELAY_SECONDS}s")
        print(f"Warm-up Mode:      {cls.WARMUP_MODE}")
        print(f"API Key:           {'*' * 20}{cls.BREVO_API_KEY[-4:] if cls.BREVO_API_KEY else 'NOT SET'}")
        print("=" * 60)
        print()
