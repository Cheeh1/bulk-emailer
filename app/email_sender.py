"""
Email sender orchestrator that combines all components.
"""
from typing import Optional, Dict
from app.brevo_client import BrevoClient
from app.template_engine import TemplateEngine, EmailTemplate
from app.lead_loader import Lead
from app.logger import EmailLogger
from app.rate_limiter import RateLimiter
from app.warmup_manager import WarmupManager
from app.suppression import SuppressionManager


class EmailSender:
    """Orchestrates the email sending process."""
    
    def __init__(
        self,
        brevo_client: BrevoClient,
        template_engine: TemplateEngine,
        logger: EmailLogger,
        rate_limiter: RateLimiter,
        warmup_manager: WarmupManager,
        suppression_manager: SuppressionManager,
        sender_name: str = "Team",
        selected_template: Optional[str] = None
    ):
        """Initialize email sender.
        
        Args:
            brevo_client: Brevo API client
            template_engine: Template engine for rendering emails
            logger: Logger for tracking operations
            rate_limiter: Rate limiter for throttling
            warmup_manager: Warm-up manager for send limits
            suppression_manager: Suppression list manager
            sender_name: Name to use in email signature
            selected_template: Optional specific template filename to use
        """
        self.brevo_client = brevo_client
        self.template_engine = template_engine
        self.logger = logger
        self.rate_limiter = rate_limiter
        self.warmup_manager = warmup_manager
        self.suppression_manager = suppression_manager
        self.sender_name = sender_name
        self.selected_template = selected_template
        
        # Counters
        self.sent_count = 0
        self.skipped_count = 0
        self.error_count = 0
    
    def send_to_lead(self, lead: Lead) -> bool:
        """Send email to a single lead.
        
        Args:
            lead: Lead to send email to
            
        Returns:
            True if email was sent successfully, False otherwise
        """
        # Check suppression list
        if self.suppression_manager.is_suppressed(lead.email):
            self.logger.skipped(lead.email, "suppressed")
            self.skipped_count += 1
            return False
        
        # Check warm-up limit
        if not self.warmup_manager.can_send_more():
            self.logger.warning(f"Daily limit reached ({self.warmup_manager.get_daily_limit()})")
            return False
        
        try:
            # Get template (either selected or random)
            if self.selected_template:
                template = self.template_engine.get_template_by_name(self.selected_template)
                if not template:
                    self.logger.error(lead.email, f"Template '{self.selected_template}' not found, using random")
                    template = self.template_engine.get_random_template()
            else:
                template = self.template_engine.get_random_template()
            
            # Prepare template variables
            variables = {
                'sender_name': self.sender_name,
                'first_name': lead.first_name,
                'last_name': lead.last_name,
                'company': lead.company,
                'custom_note': lead.custom_note,
                'value_prop': 'productivity and efficiency'  # Default value prop
            }
            
            # Render template
            subject, body = self.template_engine.render(template, variables)
            
            # Send email
            result = self.brevo_client.send_email(
                to_email=lead.email,
                subject=subject,
                body=body,
                category="cold_outreach"
            )
            
            if result['success']:
                # Record successful send
                self.warmup_manager.record_send(lead.email, template.filename)
                self.logger.sent(lead.email, template.filename, lead.get_full_name())
                self.sent_count += 1
                return True
            else:
                # Handle send error
                self.logger.error(lead.email, result['message'])
                self.error_count += 1
                
                # Check if it's a bounce/invalid email error
                if 'bounce' in result['message'].lower() or 'invalid' in result['message'].lower():
                    self.suppression_manager.add(lead.email, "bounce")
                    self.logger.bounced(lead.email)
                
                return False
        
        except Exception as e:
            self.logger.error(lead.email, str(e))
            self.error_count += 1
            return False
    
    def send_batch(self, leads: list[Lead], max_sends: Optional[int] = None) -> Dict[str, int]:
        """Send emails to a batch of leads.
        
        Args:
            leads: List of leads to send to
            max_sends: Maximum number of emails to send (None for no limit)
            
        Returns:
            Dictionary with statistics
        """
        # Reset counters
        self.sent_count = 0
        self.skipped_count = 0
        self.error_count = 0
        
        # Determine how many we can send
        remaining_today = self.warmup_manager.get_remaining_sends()
        
        if max_sends is not None:
            sends_to_do = min(max_sends, remaining_today, len(leads))
        else:
            sends_to_do = min(remaining_today, len(leads))
        
        self.logger.info(f"Starting batch send: {sends_to_do} emails")
        self.logger.info(f"Warm-up status: Day {self.warmup_manager.get_warmup_day()}, Limit: {self.warmup_manager.get_daily_limit()}")
        
        # Send emails
        for i, lead in enumerate(leads[:sends_to_do], start=1):
            # Check if we can still send
            if not self.warmup_manager.can_send_more():
                self.logger.warning("Daily limit reached, stopping batch")
                break
            
            self.logger.info(f"[{i}/{sends_to_do}] Processing: {lead.email}")
            
            # Send email
            success = self.send_to_lead(lead)
            
            # Wait between sends (except for last one)
            if i < sends_to_do and success:
                delay = self.rate_limiter.wait()
                self.logger.info(f"Waiting {delay:.1f}s before next send...")
        
        # Log summary
        self.logger.daily_summary(self.sent_count, self.skipped_count, self.error_count)
        
        return {
            'sent': self.sent_count,
            'skipped': self.skipped_count,
            'errors': self.error_count,
            'total_processed': self.sent_count + self.skipped_count + self.error_count
        }
    
    def get_stats(self) -> Dict[str, int]:
        """Get current sending statistics.
        
        Returns:
            Dictionary with current stats
        """
        return {
            'sent': self.sent_count,
            'skipped': self.skipped_count,
            'errors': self.error_count
        }
