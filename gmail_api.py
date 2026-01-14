"""
Gmail API Integration for Email Sending
Handles OAuth2 authentication and email sending via Gmail API
"""

import os
import base64
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Optional
import logging

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    print("Google API libraries not installed. Run: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    raise

logger = logging.getLogger(__name__)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.send', 
          'https://www.googleapis.com/auth/gmail.readonly']


class GmailAPI:
    """Gmail API client for sending emails"""
    
    def __init__(self, credentials_file: str = 'credentials.json', 
                 token_file: str = 'token.json'):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with Gmail API using OAuth2"""
        creds = None
        
        # Load existing token if available
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
        
        # If no valid credentials, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(
                        f"Credentials file '{self.credentials_file}' not found. "
                        "Please download OAuth2 credentials from Google Cloud Console."
                    )
                
                logger.info("Starting OAuth2 authentication flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next time
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
            logger.info("Credentials saved successfully")
        
        # Build Gmail API service
        self.service = build('gmail', 'v1', credentials=creds)
        logger.info("Gmail API authenticated successfully")
    
    def create_message(self, to: str, subject: str, body_html: str, 
                      body_text: str = None, from_email: str = 'me') -> Dict:
        """
        Create email message
        
        Args:
            to: Recipient email
            subject: Email subject
            body_html: HTML body
            body_text: Plain text body (optional)
            from_email: Sender email ('me' for authenticated user)
        
        Returns:
            Email message dict
        """
        # Create multipart message
        message = MIMEMultipart('alternative')
        message['To'] = to
        message['Subject'] = subject
        
        # Add plain text version (for better deliverability)
        if body_text:
            text_part = MIMEText(body_text, 'plain')
            message.attach(text_part)
        else:
            # Convert HTML to plain text (simple version)
            plain_text = body_html.replace('<br>', '\n').replace('</p>', '\n\n')
            # Remove HTML tags
            import re
            plain_text = re.sub('<[^<]+?>', '', plain_text)
            text_part = MIMEText(plain_text, 'plain')
            message.attach(text_part)
        
        # Add HTML version
        html_part = MIMEText(body_html, 'html')
        message.attach(html_part)
        
        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        return {'raw': raw_message}
    
    def send_email(self, to: str, subject: str, body: str, 
                   is_html: bool = False) -> Dict:
        """
        Send email via Gmail API
        
        Args:
            to: Recipient email
            subject: Email subject
            body: Email body
            is_html: Whether body is HTML
        
        Returns:
            Dict with message_id and status
        """
        try:
            # Convert plain text to simple HTML if needed
            if not is_html:
                body_html = f"<html><body><pre style='font-family: Arial, sans-serif; white-space: pre-wrap;'>{body}</pre></body></html>"
            else:
                body_html = body
            
            # Create message
            message = self.create_message(to, subject, body_html)
            
            # Send message
            result = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            
            message_id = result.get('id')
            logger.info(f"Email sent successfully to {to} - Message ID: {message_id}")
            
            return {
                'success': True,
                'message_id': message_id,
                'recipient': to,
                'subject': subject
            }
            
        except HttpError as error:
            logger.error(f"Gmail API error: {error}")
            return {
                'success': False,
                'error': str(error),
                'recipient': to,
                'subject': subject
            }
        except Exception as error:
            logger.error(f"Unexpected error sending email: {error}")
            return {
                'success': False,
                'error': str(error),
                'recipient': to,
                'subject': subject
            }
    
    def get_sending_quota(self) -> Dict:
        """
        Get current sending quota information
        Note: Gmail doesn't provide direct quota API, this is estimated
        """
        return {
            'daily_limit': 500,  # Standard Gmail API limit
            'note': 'Gmail allows ~500 emails per day for standard accounts'
        }


def test_gmail_api():
    """Test Gmail API connection and sending"""
    logging.basicConfig(level=logging.INFO)
    
    try:
        gmail = GmailAPI()
        
        # Get quota
        quota = gmail.get_sending_quota()
        print(f"Sending quota: {quota}")
        
        # Test send (to yourself)
        print("\nTo test sending, provide your email:")
        test_email = input("Your email (or press Enter to skip): ").strip()
        
        if test_email:
            result = gmail.send_email(
                to=test_email,
                subject="Test Email from Gmail API",
                body="This is a test email sent via Gmail API automation system.\n\nIf you received this, the system is working correctly!",
                is_html=False
            )
            
            print(f"\nSend result: {json.dumps(result, indent=2)}")
        
        print("\n✅ Gmail API test completed!")
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("\nTo set up Gmail API:")
        print("1. Go to Google Cloud Console (console.cloud.google.com)")
        print("2. Create a new project")
        print("3. Enable Gmail API")
        print("4. Create OAuth2 credentials (Desktop app)")
        print("5. Download credentials.json and place in this directory")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    test_gmail_api()
