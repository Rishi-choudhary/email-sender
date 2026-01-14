"""
Email Tracking Database Manager
Tracks sent emails, delivery status, errors, and retries
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class EmailDatabase:
    """Manages email tracking database"""
    
    def __init__(self, db_path: str = 'email_tracking.db'):
        self.db_path = db_path
        self.conn = None
        self.initialize_db()
    
    def initialize_db(self):
        """Create database tables if they don't exist"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        cursor = self.conn.cursor()
        
        # Sent emails table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sent_emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER,
                recipient_email TEXT NOT NULL,
                recipient_name TEXT,
                company TEXT,
                subject TEXT,
                body TEXT,
                template_id TEXT,
                sent_at TIMESTAMP,
                status TEXT DEFAULT 'pending',
                message_id TEXT,
                spam_score REAL,
                retry_count INTEGER DEFAULT 0,
                error_message TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Bounces table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bounces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_id INTEGER,
                recipient_email TEXT,
                bounce_type TEXT,
                bounce_reason TEXT,
                bounced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (email_id) REFERENCES sent_emails(id)
            )
        ''')
        
        # Campaign statistics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS campaign_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_name TEXT,
                total_leads INTEGER,
                emails_sent INTEGER DEFAULT 0,
                emails_failed INTEGER DEFAULT 0,
                avg_spam_score REAL,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                status TEXT DEFAULT 'running'
            )
        ''')
        
        self.conn.commit()
        logger.info(f"Database initialized at {self.db_path}")
    
    def create_campaign(self, campaign_name: str, total_leads: int) -> int:
        """Create a new campaign record"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO campaign_stats (campaign_name, total_leads, started_at)
            VALUES (?, ?, ?)
        ''', (campaign_name, total_leads, datetime.now()))
        self.conn.commit()
        return cursor.lastrowid
    
    def log_email_sent(self, lead_data: Dict, subject: str, body: str, 
                       template_id: str, message_id: str, spam_score: float) -> int:
        """Log a successfully sent email"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO sent_emails (
                lead_id, recipient_email, recipient_name, company,
                subject, body, template_id, sent_at, status,
                message_id, spam_score, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            lead_data.get('id'),
            lead_data.get('email'),
            f"{lead_data.get('first_name', '')} {lead_data.get('last_name', '')}",
            lead_data.get('company'),
            subject,
            body,
            template_id,
            datetime.now(),
            'sent',
            message_id,
            spam_score,
            json.dumps(lead_data)
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def log_email_failed(self, lead_data: Dict, error_message: str, 
                        retry_count: int = 0) -> int:
        """Log a failed email attempt"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO sent_emails (
                lead_id, recipient_email, recipient_name, company,
                status, error_message, retry_count, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            lead_data.get('id'),
            lead_data.get('email'),
            f"{lead_data.get('first_name', '')} {lead_data.get('last_name', '')}",
            lead_data.get('company'),
            'failed',
            error_message,
            retry_count,
            json.dumps(lead_data)
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def update_campaign_stats(self, campaign_id: int, sent: int = 0, 
                            failed: int = 0, avg_spam_score: float = None):
        """Update campaign statistics"""
        cursor = self.conn.cursor()
        
        if avg_spam_score is not None:
            cursor.execute('''
                UPDATE campaign_stats
                SET emails_sent = emails_sent + ?,
                    emails_failed = emails_failed + ?,
                    avg_spam_score = ?
                WHERE id = ?
            ''', (sent, failed, avg_spam_score, campaign_id))
        else:
            cursor.execute('''
                UPDATE campaign_stats
                SET emails_sent = emails_sent + ?,
                    emails_failed = emails_failed + ?
                WHERE id = ?
            ''', (sent, failed, campaign_id))
        
        self.conn.commit()
    
    def complete_campaign(self, campaign_id: int):
        """Mark campaign as completed"""
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE campaign_stats
            SET completed_at = ?, status = 'completed'
            WHERE id = ?
        ''', (datetime.now(), campaign_id))
        self.conn.commit()
    
    def get_campaign_progress(self, campaign_id: int) -> Dict:
        """Get current campaign progress"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM campaign_stats WHERE id = ?
        ''', (campaign_id,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return {}
    
    def get_sent_emails(self, campaign_id: int = None, 
                       status: str = None) -> List[Dict]:
        """Get sent emails, optionally filtered"""
        cursor = self.conn.cursor()
        
        query = 'SELECT * FROM sent_emails WHERE 1=1'
        params = []
        
        if status:
            query += ' AND status = ?'
            params.append(status)
        
        query += ' ORDER BY sent_at DESC'
        
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_failed_emails(self) -> List[Dict]:
        """Get all failed emails for retry"""
        return self.get_sent_emails(status='failed')
    
    def log_bounce(self, email_id: int, recipient: str, 
                   bounce_type: str, reason: str):
        """Log an email bounce"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO bounces (email_id, recipient_email, bounce_type, bounce_reason)
            VALUES (?, ?, ?, ?)
        ''', (email_id, recipient, bounce_type, reason))
        
        # Update email status
        cursor.execute('''
            UPDATE sent_emails SET status = 'bounced' WHERE id = ?
        ''', (email_id,))
        
        self.conn.commit()
    
    def get_stats_summary(self) -> Dict:
        """Get overall statistics summary"""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total_emails,
                SUM(CASE WHEN status = 'sent' THEN 1 ELSE 0 END) as successful,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                SUM(CASE WHEN status = 'bounced' THEN 1 ELSE 0 END) as bounced,
                AVG(spam_score) as avg_spam_score
            FROM sent_emails
        ''')
        
        row = cursor.fetchone()
        return dict(row) if row else {}
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")


if __name__ == "__main__":
    # Test the database
    logging.basicConfig(level=logging.INFO)
    
    db = EmailDatabase('test_email_tracking.db')
    
    # Create test campaign
    campaign_id = db.create_campaign('Test Campaign', 100)
    print(f"Created campaign: {campaign_id}")
    
    # Log test email
    test_lead = {
        'id': 1,
        'email': 'test@example.com',
        'first_name': 'Test',
        'last_name': 'User',
        'company': 'Test Corp'
    }
    
    email_id = db.log_email_sent(
        test_lead, 
        'Test Subject', 
        'Test Body',
        'template_v1',
        'msg123',
        25.5
    )
    print(f"Logged email: {email_id}")
    
    # Update stats
    db.update_campaign_stats(campaign_id, sent=1, avg_spam_score=25.5)
    
    # Get progress
    progress = db.get_campaign_progress(campaign_id)
    print(f"Campaign progress: {progress}")
    
    # Get summary
    summary = db.get_stats_summary()
    print(f"Stats summary: {summary}")
    
    db.close()
    print("Database test completed!")
