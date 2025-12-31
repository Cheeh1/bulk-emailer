"""
SendGrid API client wrapper for sending emails.
"""
import uuid
from typing import Dict, Optional
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import (
    Mail, Email, To, Content, 
    ReplyTo, Category,
    TrackingSettings, OpenTracking
)
from python_http_client.exceptions import HTTPError


class SendGridClient:
    """Wrapper for SendGrid API operations."""
    
    def __init__(self, api_key: str, from_email: str, from_name: str, reply_to: str):
        """Initialize SendGrid client.
        
        Args:
            api_key: SendGrid API key
            from_email: Sender email address
            from_name: Sender name
            reply_to: Reply-to email address
        """
        self.api_key = api_key
        self.from_email = from_email
        self.from_name = from_name
        self.reply_to = reply_to
        self.client = SendGridAPIClient(api_key)
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        category: Optional[str] = None
    ) -> Dict[str, any]:
        """Send an email via SendGrid API.
        
        Args:
            to_email: Recipient email address
            subject: Email subject line
            body: Email body (plain text)
            category: Category for tracking (optional)
            
        Returns:
            Dictionary with send result {'success': bool, 'status_code': int, 'message': str}
        """
        try:
            # Create email message
            message = Mail(
                from_email=Email(self.from_email, self.from_name),
                to_emails=To(to_email),
                subject=subject,
                plain_text_content=Content("text/plain", body)
            )
            
            # Set Reply-To
            message.reply_to = ReplyTo(self.reply_to)
            
            # Add category for tracking
            if category:
                message.add_category(Category(category))
            else:
                message.add_category(Category("cold_outreach"))
            
            # Enable open tracking only (no click tracking)
            message.tracking_settings = TrackingSettings()
            message.tracking_settings.open_tracking = OpenTracking(enable=True)
            
            # Send email
            response = self.client.send(message)
            
            # Generate message_id for logging
            message_id = f"<{uuid.uuid4()}@{self.from_email.split('@')[1]}>"
            
            return {
                'success': True,
                'status_code': response.status_code,
                'message': 'Email sent successfully',
                'message_id': message_id
            }
        
        except HTTPError as e:
            error_msg = str(e)
            try:
                # Try to parse error response
                if hasattr(e, 'body'):
                    error_msg = e.body.decode('utf-8')
            except:
                pass
            
            return {
                'success': False,
                'status_code': e.status_code if hasattr(e, 'status_code') else 0,
                'message': f'SendGrid API error: {error_msg}'
            }
        
        except Exception as e:
            return {
                'success': False,
                'status_code': 0,
                'message': f'Unexpected error: {str(e)}'
            }
    
    def test_connection(self) -> bool:
        """Test SendGrid API connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Try to get API key info (this validates the key)
            response = self.client.client.api_keys.get()
            return response.status_code == 200
        except:
            return False
