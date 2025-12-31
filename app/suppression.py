"""
Suppression list manager for bounced and invalid emails.
"""
import json
import os
from typing import Set, List
from datetime import datetime


class SuppressionManager:
    """Manages suppression list for bounced and invalid emails."""
    
    def __init__(self, suppression_file: str = "logs/suppression.json"):
        """Initialize suppression manager.
        
        Args:
            suppression_file: Path to the suppression list file
        """
        self.suppression_file = suppression_file
        self.suppressed_emails: Set[str] = set()
        self._load()
    
    def _load(self) -> None:
        """Load suppression list from file."""
        if os.path.exists(self.suppression_file):
            try:
                with open(self.suppression_file, 'r') as f:
                    data = json.load(f)
                    self.suppressed_emails = set(data.get('emails', []))
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load suppression file: {e}")
                self.suppressed_emails = set()
        else:
            # Create directory if needed
            os.makedirs(os.path.dirname(self.suppression_file), exist_ok=True)
    
    def _save(self) -> None:
        """Save suppression list to file."""
        data = {
            'emails': list(self.suppressed_emails),
            'count': len(self.suppressed_emails),
            'last_updated': datetime.now().isoformat()
        }
        
        os.makedirs(os.path.dirname(self.suppression_file), exist_ok=True)
        
        with open(self.suppression_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def add(self, email: str, reason: str = "bounce") -> None:
        """Add an email to the suppression list.
        
        Args:
            email: Email address to suppress
            reason: Reason for suppression (e.g., "bounce", "invalid", "unsubscribe")
        """
        email = email.lower().strip()
        if email not in self.suppressed_emails:
            self.suppressed_emails.add(email)
            self._save()
            print(f"Added to suppression list: {email} (reason: {reason})")
    
    def is_suppressed(self, email: str) -> bool:
        """Check if an email is in the suppression list.
        
        Args:
            email: Email address to check
            
        Returns:
            True if email is suppressed, False otherwise
        """
        return email.lower().strip() in self.suppressed_emails
    
    def remove(self, email: str) -> bool:
        """Remove an email from the suppression list.
        
        Args:
            email: Email address to remove
            
        Returns:
            True if email was removed, False if it wasn't in the list
        """
        email = email.lower().strip()
        if email in self.suppressed_emails:
            self.suppressed_emails.remove(email)
            self._save()
            return True
        return False
    
    def get_all(self) -> List[str]:
        """Get all suppressed emails.
        
        Returns:
            List of suppressed email addresses
        """
        return sorted(list(self.suppressed_emails))
    
    def count(self) -> int:
        """Get count of suppressed emails.
        
        Returns:
            Number of suppressed emails
        """
        return len(self.suppressed_emails)
    
    def bulk_add(self, emails: List[str], reason: str = "bulk_import") -> int:
        """Add multiple emails to suppression list.
        
        Args:
            emails: List of email addresses to suppress
            reason: Reason for suppression
            
        Returns:
            Number of new emails added
        """
        initial_count = len(self.suppressed_emails)
        for email in emails:
            self.suppressed_emails.add(email.lower().strip())
        
        added_count = len(self.suppressed_emails) - initial_count
        if added_count > 0:
            self._save()
            print(f"Added {added_count} emails to suppression list (reason: {reason})")
        
        return added_count
