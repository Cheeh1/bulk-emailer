#!/usr/bin/env python3
"""
Bulk Cold Email Outreach System
Main entry point for the email sender application.
"""
import sys
from app.config import Config
from app.logger import EmailLogger
from app.rate_limiter import RateLimiter
from app.suppression import SuppressionManager
from app.warmup_manager import WarmupManager
from app.lead_loader import LeadLoader
from app.template_engine import TemplateEngine
from app.brevo_client import BrevoClient
from app.email_sender import EmailSender


def main():
    """Main application entry point."""
    
    print("\n" + "=" * 60)
    print("BULK COLD EMAIL OUTREACH SYSTEM")
    print("=" * 60 + "\n")
    
    try:
        # Step 1: Load and validate configuration
        print("📋 Loading configuration...")
        Config.validate()
        Config.display()
        
        # Step 2: Initialize components
        print("🔧 Initializing components...")
        
        # Logger
        logger = EmailLogger(Config.LOG_FILE)
        logger.info("Application started")
        
        # Rate limiter
        rate_limiter = RateLimiter(
            min_delay=Config.MIN_DELAY_SECONDS,
            max_delay=Config.MAX_DELAY_SECONDS
        )
        
        # Suppression manager
        suppression_manager = SuppressionManager(Config.SUPPRESSION_FILE)
        logger.info(f"Loaded suppression list: {suppression_manager.count()} emails")
        
        # Warm-up manager
        warmup_manager = WarmupManager(
            sent_log_file=Config.SENT_LOG_FILE,
            warmup_mode=Config.WARMUP_MODE,
            max_daily_limit=Config.DAILY_SEND_LIMIT
        )
        
        # Display warm-up status
        warmup_status = warmup_manager.get_warmup_status()
        print(f"\n🔥 Warm-up Status:")
        print(f"   Mode:          {'ENABLED' if warmup_status['warmup_mode'] else 'DISABLED'}")
        print(f"   Day:           {warmup_status['warmup_day']}")
        print(f"   Daily Limit:   {warmup_status['daily_limit']}")
        print(f"   Sent Today:    {warmup_status['sent_today']}")
        print(f"   Remaining:     {warmup_status['remaining_today']}")
        print(f"   Total Sent:    {warmup_status['total_sent']}")
        
        # Check if we can send today
        if warmup_status['remaining_today'] == 0:
            print("\n⚠️  Daily limit already reached. No emails will be sent today.")
            logger.warning("Daily limit reached - no sends performed")
            return
        
        # Template engine
        print(f"\n📝 Loading email templates from {Config.TEMPLATES_DIR}...")
        template_engine = TemplateEngine(Config.TEMPLATES_DIR)
        available_templates = template_engine.get_template_names()
        print(f"   Available templates: {', '.join(available_templates)}")
        
        # Template selection
        selected_template = Config.SELECTED_TEMPLATE
        if selected_template:
            if selected_template in available_templates:
                print(f"   ✓ Using selected template: {selected_template}")
            else:
                print(f"   ⚠️  Template '{selected_template}' not found, will use random rotation")
                selected_template = None
        else:
            # Interactive template selection
            print(f"\n   Select template mode:")
            print(f"   1. Random rotation (recommended for deliverability)")
            print(f"   2. Choose specific template")
            
            choice = input("   Enter choice (1 or 2, default=1): ").strip() or "1"
            
            if choice == "2":
                print(f"\n   Available templates:")
                for i, tmpl in enumerate(available_templates, 1):
                    print(f"   {i}. {tmpl}")
                
                tmpl_choice = input(f"   Select template (1-{len(available_templates)}): ").strip()
                try:
                    tmpl_idx = int(tmpl_choice) - 1
                    if 0 <= tmpl_idx < len(available_templates):
                        selected_template = available_templates[tmpl_idx]
                        print(f"   ✓ Selected: {selected_template}")
                    else:
                        print(f"   ⚠️  Invalid choice, using random rotation")
                except ValueError:
                    print(f"   ⚠️  Invalid input, using random rotation")
        
        # Brevo client
        print(f"\n📧 Initializing Brevo client...")
        brevo_client = BrevoClient(
            api_key=Config.BREVO_API_KEY,
            from_email=Config.FROM_EMAIL,
            from_name=Config.FROM_NAME,
            reply_to=Config.REPLY_TO
        )
        
        # Load leads
        print(f"\n👥 Loading leads from {Config.LEADS_FILE}...")
        lead_loader = LeadLoader(Config.LEADS_FILE)
        
        # Get sent emails and suppressed emails
        sent_emails = warmup_manager.get_sent_emails()
        suppressed_emails = set(suppression_manager.get_all())
        
        # Load and validate leads
        leads, skip_reasons = lead_loader.load(sent_emails, suppressed_emails)
        
        total_in_csv = lead_loader.count_total_leads()
        print(f"   Total in CSV:  {total_in_csv}")
        print(f"   Valid leads:   {len(leads)}")
        print(f"   Skipped:       {len(skip_reasons)}")
        
        if skip_reasons:
            print(f"\n⚠️  Skipped leads summary:")
            for reason in skip_reasons[:10]:  # Show first 10
                print(f"   - {reason}")
            if len(skip_reasons) > 10:
                print(f"   ... and {len(skip_reasons) - 10} more")
        
        if not leads:
            print("\n⚠️  No valid leads to process. Exiting.")
            logger.warning("No valid leads to process")
            return
        
        # Create email sender
        email_sender = EmailSender(
            brevo_client=brevo_client,
            template_engine=template_engine,
            logger=logger,
            rate_limiter=rate_limiter,
            warmup_manager=warmup_manager,
            suppression_manager=suppression_manager,
            sender_name=Config.FROM_NAME,
            selected_template=selected_template
        )
        
        # Confirm before sending
        print(f"\n🚀 Ready to send!")
        print(f"   Will send up to: {warmup_status['remaining_today']} emails")
        print(f"   Available leads: {len(leads)}")
        print(f"   Delay range:     {Config.MIN_DELAY_SECONDS}-{Config.MAX_DELAY_SECONDS}s")
        
        response = input("\n   Proceed with sending? (yes/no): ").strip().lower()
        
        if response not in ['yes', 'y']:
            print("\n❌ Send cancelled by user.")
            logger.info("Send cancelled by user")
            return
        
        # Send emails
        print("\n" + "=" * 60)
        print("SENDING EMAILS")
        print("=" * 60 + "\n")
        
        results = email_sender.send_batch(leads)
        
        # Final summary
        print("\n" + "=" * 60)
        print("FINAL SUMMARY")
        print("=" * 60)
        print(f"✅ Successfully sent:  {results['sent']}")
        print(f"⏭️  Skipped:           {results['skipped']}")
        print(f"❌ Errors:            {results['errors']}")
        print(f"📊 Total processed:   {results['total_processed']}")
        print("=" * 60 + "\n")
        
        logger.info("Application finished successfully")
    
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("   Make sure all required files exist.")
        sys.exit(1)
    
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation interrupted by user.")
        sys.exit(0)
    
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
