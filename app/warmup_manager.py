"""
Warm-up manager for gradual email sending volume increase.
"""
import json
import os
from datetime import datetime, date
from typing import Dict, Optional


class WarmupManager:
    """Manages email warm-up schedule and daily send limits."""
    
    # Warm-up schedule: day_range -> daily_limit
    WARMUP_SCHEDULE = {
        (1, 3): 20,
        (4, 7): 40,
        (8, 14): 80,
        (15, float('inf')): None  # Use configured DAILY_SEND_LIMIT
    }
    
    def __init__(self, sent_log_file: str = "logs/sent_emails.json", 
                 warmup_mode: bool = True,
                 max_daily_limit: int = 50):
        """Initialize warm-up manager.
        
        Args:
            sent_log_file: Path to the sent emails log file
            warmup_mode: Whether warm-up mode is enabled
            max_daily_limit: Maximum daily send limit after warm-up
        """
        self.sent_log_file = sent_log_file
        self.warmup_mode = warmup_mode
        self.max_daily_limit = max_daily_limit
        self.sent_history: Dict = {}
        self._load()
    
    def _load(self) -> None:
        """Load sent email history from file."""
        if os.path.exists(self.sent_log_file):
            try:
                with open(self.sent_log_file, 'r') as f:
                    self.sent_history = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load sent history: {e}")
                self.sent_history = {}
        else:
            os.makedirs(os.path.dirname(self.sent_log_file), exist_ok=True)
    
    def _save(self) -> None:
        """Save sent email history to file."""
        os.makedirs(os.path.dirname(self.sent_log_file), exist_ok=True)
        with open(self.sent_log_file, 'w') as f:
            json.dump(self.sent_history, f, indent=2)
    
    def get_warmup_day(self) -> int:
        """Calculate which day of warm-up we're on.
        
        Returns:
            Day number (1 = first day)
        """
        if 'start_date' not in self.sent_history:
            # First time running
            self.sent_history['start_date'] = date.today().isoformat()
            self._save()
            return 1
        
        start_date = date.fromisoformat(self.sent_history['start_date'])
        today = date.today()
        days_elapsed = (today - start_date).days + 1  # +1 because day 1 is the start date
        
        return days_elapsed
    
    def get_daily_limit(self) -> int:
        """Get the current daily send limit based on warm-up schedule.
        
        Returns:
            Daily send limit for today
        """
        if not self.warmup_mode:
            return self.max_daily_limit
        
        warmup_day = self.get_warmup_day()
        
        # Find the appropriate limit from schedule
        for (start_day, end_day), limit in self.WARMUP_SCHEDULE.items():
            if start_day <= warmup_day <= end_day:
                return limit if limit is not None else self.max_daily_limit
        
        # Default to max limit if beyond schedule
        return self.max_daily_limit
    
    def get_sent_today(self) -> int:
        """Get number of emails sent today.
        
        Returns:
            Count of emails sent today
        """
        today_str = date.today().isoformat()
        
        if 'daily_counts' not in self.sent_history:
            self.sent_history['daily_counts'] = {}
        
        return self.sent_history['daily_counts'].get(today_str, 0)
    
    def can_send_more(self) -> bool:
        """Check if we can send more emails today.
        
        Returns:
            True if under daily limit, False otherwise
        """
        sent_today = self.get_sent_today()
        daily_limit = self.get_daily_limit()
        return sent_today < daily_limit
    
    def get_remaining_sends(self) -> int:
        """Get number of emails we can still send today.
        
        Returns:
            Number of remaining sends allowed today
        """
        sent_today = self.get_sent_today()
        daily_limit = self.get_daily_limit()
        return max(0, daily_limit - sent_today)
    
    def record_send(self, email: str, template: str) -> None:
        """Record that an email was sent.
        
        Args:
            email: Email address that was sent to
            template: Template name that was used
        """
        today_str = date.today().isoformat()
        
        # Initialize structures if needed
        if 'daily_counts' not in self.sent_history:
            self.sent_history['daily_counts'] = {}
        
        if 'sent_emails' not in self.sent_history:
            self.sent_history['sent_emails'] = {}
        
        # Increment daily count
        self.sent_history['daily_counts'][today_str] = self.get_sent_today() + 1
        
        # Record email details
        self.sent_history['sent_emails'][email] = {
            'date': today_str,
            'template': template,
            'timestamp': datetime.now().isoformat()
        }
        
        self._save()
    
    def get_sent_emails(self) -> set:
        """Get set of all emails that have been sent.
        
        Returns:
            Set of email addresses
        """
        if 'sent_emails' not in self.sent_history:
            return set()
        
        return set(self.sent_history['sent_emails'].keys())
    
    def get_warmup_status(self) -> Dict:
        """Get current warm-up status information.
        
        Returns:
            Dictionary with warm-up status details
        """
        warmup_day = self.get_warmup_day()
        daily_limit = self.get_daily_limit()
        sent_today = self.get_sent_today()
        remaining = self.get_remaining_sends()
        
        return {
            'warmup_mode': self.warmup_mode,
            'warmup_day': warmup_day,
            'daily_limit': daily_limit,
            'sent_today': sent_today,
            'remaining_today': remaining,
            'total_sent': len(self.get_sent_emails())
        }
    
    def reset_warmup(self) -> None:
        """Reset warm-up schedule (start over from day 1)."""
        self.sent_history = {}
        self._save()
        print("Warm-up schedule has been reset")
