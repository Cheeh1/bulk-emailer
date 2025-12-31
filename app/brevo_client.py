"""
Brevo (Sendinblue) API client wrapper for sending emails.
"""
import uuid
from typing import Dict, Optional
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException


class BrevoClient:
    """Wrapper for Brevo API operations."""
    
    def __init__(self, api_key: str, from_email: str, from_name: str, reply_to: str):
        """Initialize Brevo client.
        
        Args:
            api_key: Brevo API key
            from_email: Sender email address
            from_name: Sender name
            reply_to: Reply-to email address
        """
        self.api_key = api_key
        self.from_email = from_email
        self.from_name = from_name
        self.reply_to = reply_to
        
        # Configure API key authorization
        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key['api-key'] = api_key
        
        # Create API instance
        self.api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
            sib_api_v3_sdk.ApiClient(configuration)
        )
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        category: Optional[str] = None
    ) -> Dict[str, any]:
        """Send an email via Brevo API.
        
        Args:
            to_email: Recipient email address
            subject: Email subject line
            body: Email body (plain text)
            category: Category for tracking (optional)
            
        Returns:
            Dictionary with send result {'success': bool, 'status_code': int, 'message': str}
        """
        try:
            # Create sender
            sender = sib_api_v3_sdk.SendSmtpEmailSender(
                name=self.from_name,
                email=self.from_email
            )
            
            # Create recipient
            to = [sib_api_v3_sdk.SendSmtpEmailTo(email=to_email)]
            
            # Create reply-to
            reply_to_obj = sib_api_v3_sdk.SendSmtpEmailReplyTo(
                email=self.reply_to,
                name=self.from_name
            )
            
            # Add tags for tracking
            tags = [category] if category else ["cold_outreach"]
            
            # Create email object
            send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
                sender=sender,
                to=to,
                reply_to=reply_to_obj,
                subject=subject,
                text_content=body,
                tags=tags
            )
            
            # Send email
            api_response = self.api_instance.send_transac_email(send_smtp_email)
            
            return {
                'success': True,
                'status_code': 200,
                'message': 'Email sent successfully',
                'message_id': api_response.message_id if hasattr(api_response, 'message_id') else None
            }
        
        except ApiException as e:
            error_msg = str(e)
            
            # Parse error code
            status_code = e.status if hasattr(e, 'status') else 0
            
            return {
                'success': False,
                'status_code': status_code,
                'message': f'Brevo API error: {error_msg}'
            }
        
        except Exception as e:
            return {
                'success': False,
                'status_code': 0,
                'message': f'Unexpected error: {str(e)}'
            }
    
    def test_connection(self) -> bool:
        """Test Brevo API connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Try to get account info to validate API key
            account_api = sib_api_v3_sdk.AccountApi(
                sib_api_v3_sdk.ApiClient(sib_api_v3_sdk.Configuration())
            )
            account_api.api_client.configuration.api_key['api-key'] = self.api_key
            account_api.get_account()
            return True
        except:
            return False
