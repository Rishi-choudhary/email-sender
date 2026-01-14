"""
Main Email Automation Agent
Orchestrates the entire email sending workflow with intelligent rate limiting
"""

import json
import time
import random
import logging
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List
import yaml

from database import EmailDatabase
from ai_personalizer import AIPersonalizer
from gmail_api import GmailAPI

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('email_automation.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class EmailAutomationAgent:
    """
    Main automation agent that orchestrates email sending
    with intelligent rate limiting and error handling
    """
    
    def __init__(self, config_path: str = 'config.yaml'):
        logger.info("Initializing Email Automation Agent...")
        
        # Load configuration
        self.config = self.load_config(config_path)
        
        # Initialize components
        self.db = EmailDatabase(self.config['database']['path'])
        
        # Use MCP client for Gmail operations
        use_mcp = self.config.get('use_mcp', True)
        
        if use_mcp:
            from gmail_mcp_client import GmailMCP
            self.gmail = GmailMCP(server_script_path="gmail_mcp_server.py")
            logger.info("Using Gmail MCP server for email operations")
        else:
            from gmail_api import GmailAPI
            self.gmail = GmailAPI(
                credentials_file=self.config['gmail']['credentials_file'],
                token_file=self.config['gmail']['token_file']
            )
            logger.info("Using direct Gmail API for email operations")
        
        # Initialize AI personalizer with API key and base URL (if provided)
        ai_config = self.config['ai']
        self.personalizer = AIPersonalizer(
            api_key=ai_config.get('api_key'),
            model=ai_config['model'],
            temperature=ai_config['temperature'],
            api_base=ai_config.get('api_base')
        )
        
        # Load templates
        self.templates = self.load_templates(self.config['templates']['file'])
        
        logger.info("✅ Email Automation Agent initialized successfully")
    
    def load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    
    def load_templates(self, template_path: str) -> Dict:
        """Load email templates from JSON file"""
        with open(template_path, 'r') as f:
            templates = json.load(f)
        logger.info(f"Loaded {len(templates['templates'])} email templates")
        return templates
    
    def load_leads(self, leads_path: str) -> List[Dict]:
        """Load leads from JSON file"""
        with open(leads_path, 'r') as f:
            leads = json.load(f)
        logger.info(f"Loaded {len(leads)} leads from {leads_path}")
        return leads
    
    def is_business_hours(self) -> bool:
        """Check if current time is within business hours"""
        if not self.config['sending']['business_hours_only']:
            return True
        
        now = datetime.now()
        start_hour = self.config['sending']['start_hour']
        end_hour = self.config['sending']['end_hour']
        
        current_hour = now.hour
        
        # Check if it's a weekday (Monday=0, Sunday=6)
        is_weekday = now.weekday() < 5
        
        # Check if within business hours
        in_hours = start_hour <= current_hour < end_hour
        
        return is_weekday and in_hours
    
    def calculate_delay(self) -> float:
        """Calculate random delay between emails (in seconds)"""
        min_delay = self.config['sending']['min_delay']
        max_delay = self.config['sending']['max_delay']
        
        # Add randomness for human-like behavior
        delay = random.uniform(min_delay, max_delay)
        
        # Add occasional longer pauses (10% chance of 2x delay)
        if random.random() < 0.1:
            delay *= 2
            logger.info(f"Adding extended pause: {delay:.0f} seconds")
        
        return delay
    
    def wait_for_business_hours(self):
        """Wait until business hours if configured"""
        if not self.config['sending']['business_hours_only']:
            return
        
        while not self.is_business_hours():
            now = datetime.now()
            logger.info(f"Outside business hours. Waiting... (Current time: {now.strftime('%H:%M')})")
            time.sleep(300)  # Check every 5 minutes
    
    def send_single_email(self, lead_data: Dict, template: Dict, 
                         dry_run: bool = False) -> Dict:
        """
        Send a single personalized email
        
        Returns:
            Dict with send result
        """
        try:
            # Add sender info to lead data for personalization
            lead_data_full = {**lead_data, **self.templates['sender_info']}
            
            # Generate personalized email
            logger.info(f"Generating email for {lead_data['email']}...")
            
            # Check if AI optimizer is enabled
            use_ai_optimizer = self.config['ai'].get('use_ai_optimizer', True)
            
            subject, body, spam_score = self.personalizer.check_and_regenerate(
                lead_data_full,
                template,
                max_spam_score=self.config['spam_filter']['max_spam_score'],
                use_ai_optimizer=use_ai_optimizer
            )
            
            # Add signature
            body += self.templates['sender_info']['sender_signature']
            
            # Log spam score
            logger.info(f"Spam score: {spam_score:.1f}")
            
            # Check if spam score is acceptable
            if spam_score > self.config['spam_filter']['max_spam_score']:
                logger.warning(f"⚠️  High spam score ({spam_score}), but proceeding...")
            
            # Dry run mode - don't actually send
            if dry_run:
                logger.info(f"[DRY RUN] Would send to {lead_data['email']}")
                logger.info(f"[DRY RUN] Subject: {subject}")
                logger.info(f"[DRY RUN] Body preview: {body[:100]}...")
                return {
                    'success': True,
                    'dry_run': True,
                    'message_id': 'dry-run-' + str(time.time()),
                    'spam_score': spam_score
                }
            
            # Send email via Gmail API
            result = self.gmail.send_email(
                to=lead_data['email'],
                subject=subject,
                body=body,
                is_html=False
            )
            
            if result['success']:
                # Log to database
                self.db.log_email_sent(
                    lead_data=lead_data,
                    subject=subject,
                    body=body,
                    template_id=template['id'],
                    message_id=result['message_id'],
                    spam_score=spam_score
                )
                logger.info(f"✅ Email sent to {lead_data['email']}")
            else:
                # Log failure
                self.db.log_email_failed(
                    lead_data=lead_data,
                    error_message=result.get('error', 'Unknown error')
                )
                logger.error(f"❌ Failed to send to {lead_data['email']}: {result.get('error')}")
            
            result['spam_score'] = spam_score
            return result
            
        except Exception as e:
            logger.error(f"❌ Error sending email to {lead_data['email']}: {e}")
            self.db.log_email_failed(lead_data, str(e))
            return {
                'success': False,
                'error': str(e),
                'spam_score': 0
            }
    
    def run_campaign(self, leads_path: str, campaign_name: str = None, 
                    dry_run: bool = False):
        """
        Run complete email campaign
        
        Args:
            leads_path: Path to JSON file with leads
            campaign_name: Optional campaign name
            dry_run: If True, don't actually send emails
        """
        # Load leads
        leads = self.load_leads(leads_path)
        total_leads = len(leads)
        
        if campaign_name is None:
            campaign_name = f"Campaign_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"\n{'='*60}")
        logger.info(f"🚀 Starting Campaign: {campaign_name}")
        logger.info(f"📧 Total leads: {total_leads}")
        logger.info(f"🔧 Mode: {'DRY RUN' if dry_run else 'LIVE SENDING'}")
        logger.info(f"{'='*60}\n")
        
        # Create campaign in database
        campaign_id = self.db.create_campaign(campaign_name, total_leads)
        
        # Track statistics
        sent_count = 0
        failed_count = 0
        total_spam_score = 0
        start_time = datetime.now()
        
        # Select template (randomize if configured)
        templates_list = self.templates['templates']
        
        # Send emails
        skipped_count = 0
        for i, lead in enumerate(leads, 1):
            # Check if lead has email - handle both 'email' string and 'emails' array
            email = None
            if 'email' in lead and lead['email']:
                email = lead['email'].strip()
            elif 'emails' in lead and lead['emails']:
                # Convert emails array to single email (use first valid one)
                emails_list = lead['emails']
                if isinstance(emails_list, list) and len(emails_list) > 0:
                    # Find first valid email (not .svg, not empty)
                    for e in emails_list:
                        if e and '@' in str(e) and not str(e).endswith('.svg'):
                            email = str(e).strip()
                            # Update lead dict with the email for template
                            lead['email'] = email
                            break
            
            if not email:
                company = lead.get('company_name', 'Unknown Company')
                logger.warning(f"⏭️  SKIPPED [{i}/{total_leads}]: {company} - No email address found")
                skipped_count += 1
                continue
            
            # Wait for business hours if needed
            self.wait_for_business_hours()
            
            # Select template (random or first)
            if self.config['templates']['randomize']:
                template = random.choice(templates_list)
            else:
                template = templates_list[0]
            
            logger.info(f"\n--- [{i}/{total_leads}] Processing: {email} ---")
            
            # Send email
            result = self.send_single_email(lead, template, dry_run=dry_run)
            
            # Update statistics
            if result['success']:
                sent_count += 1
            else:
                failed_count += 1
            
            total_spam_score += result.get('spam_score', 0)
            
            # Update campaign stats
            avg_spam_score = total_spam_score / (sent_count + failed_count) if (sent_count + failed_count) > 0 else 0
            self.db.update_campaign_stats(
                campaign_id,
                sent=1 if result['success'] else 0,
                failed=1 if not result['success'] else 0,
                avg_spam_score=avg_spam_score
            )
            
            # Progress update
            progress_pct = (i / total_leads) * 100
            logger.info(f"Progress: {progress_pct:.1f}% | Sent: {sent_count} | Failed: {failed_count} | Avg Spam Score: {avg_spam_score:.1f}")
            
            # Calculate and apply delay (except for last email)
            if i < total_leads:
                delay = self.calculate_delay()
                logger.info(f"⏳ Waiting {delay:.0f} seconds before next email...")
                time.sleep(delay)
        
        # Campaign complete
        self.db.complete_campaign(campaign_id)
        end_time = datetime.now()
        duration = end_time - start_time
        
        # Calculate final average spam score
        avg_spam_score = total_spam_score / (sent_count + failed_count) if (sent_count + failed_count) > 0 else 0
        
        logger.info(f"\n{'='*60}")
        logger.info(f"✅ Campaign Complete: {campaign_name}")
        logger.info(f"{'='*60}")
        logger.info(f"📊 Results:")
        logger.info(f"  - Total leads: {total_leads}")
        logger.info(f"  - Skipped (no email): {skipped_count}")
        logger.info(f"  - Successfully sent: {sent_count}")
        logger.info(f"  - Failed: {failed_count}")
        logger.info(f"  - Success rate: {(sent_count/total_leads*100):.1f}%")
        logger.info(f"  - Average spam score: {avg_spam_score:.1f}")
        logger.info(f"  - Duration: {duration}")
        logger.info(f"  - Emails per hour: {(total_leads / (duration.total_seconds() / 3600)):.1f}")
        logger.info(f"{'='*60}\n")
        
        return {
            'campaign_id': campaign_id,
            'total': total_leads,
            'skipped': skipped_count,
            'sent': sent_count,
            'failed': failed_count,
            'avg_spam_score': avg_spam_score,
            'duration': str(duration)
        }


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='AI Email Automation Agent')
    parser.add_argument('--leads', type=str, required=True, 
                       help='Path to JSON file with leads')
    parser.add_argument('--campaign', type=str, 
                       help='Campaign name (optional)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Dry run mode - don\'t actually send emails')
    parser.add_argument('--config', type=str, default='config.yaml',
                       help='Path to configuration file')
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = EmailAutomationAgent(config_path=args.config)
    
    # Run campaign
    result = agent.run_campaign(
        leads_path=args.leads,
        campaign_name=args.campaign,
        dry_run=args.dry_run
    )
    
    print(f"\n✅ Campaign completed successfully!")
    print(f"Results: {json.dumps(result, indent=2)}")


if __name__ == "__main__":
    main()
