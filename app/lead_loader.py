"""
Lead loader module for reading and validating leads from CSV files.
"""
import csv
import re
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Lead:
    """Represents a single lead from the CSV."""
    email: str
    first_name: str
    last_name: str
    company: str
    custom_note: str
    
    def __post_init__(self):
        """Normalize data after initialization."""
        self.email = self.email.strip().lower()
        self.first_name = self.first_name.strip()
        self.last_name = self.last_name.strip()
        self.company = self.company.strip()
        self.custom_note = self.custom_note.strip()
    
    def get_full_name(self) -> str:
        """Get full name of the lead."""
        return f"{self.first_name} {self.last_name}".strip()


class LeadLoader:
    """Loads and validates leads from CSV files."""
    
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    
    def __init__(self, csv_file: str):
        """Initialize lead loader.
        
        Args:
            csv_file: Path to the CSV file containing leads
        """
        self.csv_file = csv_file
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Validate email format.
        
        Args:
            email: Email address to validate
            
        Returns:
            True if email is valid, False otherwise
        """
        return bool(LeadLoader.EMAIL_REGEX.match(email))
    
    def load(self, sent_emails: set = None, suppressed_emails: set = None) -> tuple[List[Lead], List[str]]:
        """Load leads from CSV file.
        
        Args:
            sent_emails: Set of already sent email addresses
            suppressed_emails: Set of suppressed email addresses
            
        Returns:
            Tuple of (valid_leads, skip_reasons)
        """
        if sent_emails is None:
            sent_emails = set()
        if suppressed_emails is None:
            suppressed_emails = set()
        
        valid_leads: List[Lead] = []
        skip_reasons: List[str] = []
        
        try:
            with open(self.csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                # Validate CSV headers
                required_fields = {'email'}
                if not required_fields.issubset(set(reader.fieldnames or [])):
                    raise ValueError(f"CSV must contain at least: {', '.join(required_fields)}")
                
                for row_num, row in enumerate(reader, start=2):  # Start at 2 (1 for header + 1 for first data row)
                    email = row.get('email', '').strip().lower()
                    
                    # Validate email format
                    if not email:
                        skip_reasons.append(f"Row {row_num}: Empty email")
                        continue
                    
                    if not self.is_valid_email(email):
                        skip_reasons.append(f"Row {row_num}: Invalid email format: {email}")
                        continue
                    
                    # Check if already sent
                    if email in sent_emails:
                        skip_reasons.append(f"Row {row_num}: Already sent: {email}")
                        continue
                    
                    # Check if suppressed
                    if email in suppressed_emails:
                        skip_reasons.append(f"Row {row_num}: Suppressed: {email}")
                        continue
                    
                    # Get optional fields (use defaults if missing)
                    first_name = row.get('first_name', '').strip() or 'there'
                    last_name = row.get('last_name', '').strip()
                    company = row.get('company', '').strip() or 'your company'
                    custom_note = row.get('custom_note', '').strip() or 'your recent work'
                    
                    # Create lead
                    lead = Lead(
                        email=email,
                        first_name=first_name,
                        last_name=last_name,
                        company=company,
                        custom_note=custom_note
                    )
                    
                    valid_leads.append(lead)
        
        except FileNotFoundError:
            raise FileNotFoundError(f"Lead file not found: {self.csv_file}")
        except Exception as e:
            raise Exception(f"Error loading leads: {str(e)}")
        
        return valid_leads, skip_reasons
    
    def count_total_leads(self) -> int:
        """Count total number of leads in CSV (excluding header).
        
        Returns:
            Number of leads in CSV
        """
        try:
            with open(self.csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                return sum(1 for _ in reader)
        except FileNotFoundError:
            return 0
