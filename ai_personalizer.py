"""
AI Email Personalization Engine
Generates personalized emails using AI and checks spam scores
"""

import os
import json
import random
import re
from typing import Dict, List, Tuple
import logging

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

logger = logging.getLogger(__name__)


class SpamScoreChecker:
    """Checks email content for spam indicators"""
    
    # Common spam trigger words
    SPAM_WORDS = [
        'FREE', 'CLICK HERE', 'ACT NOW', 'LIMITED TIME', 'URGENT',
        'GUARANTEE', 'NO RISK', '100%', 'WINNER', 'CONGRATULATIONS',
        'CASH', 'PRIZE', 'BONUS', 'EXTRA INCOME', 'WHILE YOU SLEEP',
        'BUY NOW', 'CALL NOW', 'ORDER NOW', 'INSTANT', 'SPECIAL PROMOTION'
    ]
    
    @staticmethod
    def calculate_spam_score(subject: str, body: str) -> float:
        """
        Calculate spam score (0-100, lower is better)
        Returns score based on various spam indicators
        """
        score = 0.0
        full_text = f"{subject} {body}".upper()
        
        # Check for spam trigger words (20 points each)
        spam_word_count = sum(1 for word in SpamScoreChecker.SPAM_WORDS if word in full_text)
        score += spam_word_count * 20
        
        # Check for excessive capitalization (max 15 points)
        if subject:
            caps_ratio = sum(1 for c in subject if c.isupper()) / max(len(subject), 1)
            if caps_ratio > 0.5:
                score += 15
        
        # Check for excessive exclamation marks (5 points each, max 20)
        exclamation_count = full_text.count('!')
        score += min(exclamation_count * 5, 20)
        
        # Check for excessive links (5 points each above 2 links)
        link_count = len(re.findall(r'https?://', body))
        if link_count > 2:
            score += (link_count - 2) * 5
        
        # Check for short subject (10 points if too short)
        if subject and len(subject) < 10:
            score += 10
        
        # Check for email that's too short (10 points)
        if len(body) < 100:
            score += 10
        
        # Check for email that's too long (5 points)
        if len(body) > 2000:
            score += 5
        
        # Check for "unsubscribe" link (good, -5 points)
        if 'unsubscribe' in body.lower():
            score -= 5
        
        # Personalization check (good, -10 points if personalized)
        if any(placeholder in body for placeholder in ['{{', 'Hi ', 'Hello ', 'Hey ']):
            score -= 10
        
        return max(0, min(score, 100))  # Clamp between 0-100
    
    @staticmethod
    def get_spam_reasons(subject: str, body: str) -> str:
        """
        Get detailed reasons why email might be flagged as spam
        Returns human-readable feedback for AI improvement
        """
        reasons = []
        full_text = f"{subject} {body}".upper()
        
        # Check spam trigger words
        found_spam_words = [word for word in SpamScoreChecker.SPAM_WORDS if word in full_text]
        if found_spam_words:
            reasons.append(f"Contains spam trigger words: {', '.join(found_spam_words[:3])}")
        
        # Check capitalization
        if subject:
            caps_ratio = sum(1 for c in subject if c.isupper()) / max(len(subject), 1)
            if caps_ratio > 0.5:
                reasons.append(f"Subject has {caps_ratio*100:.0f}% capitalization (too high)")
        
        # Check exclamation marks
        exclamation_count = full_text.count('!')
        if exclamation_count > 2:
            reasons.append(f"Too many exclamation marks ({exclamation_count})")
        
        # Check links
        link_count = len(re.findall(r'https?://', body))
        if link_count > 2:
            reasons.append(f"Too many links ({link_count})")
        
        # Check length
        if subject and len(subject) < 10:
            reasons.append("Subject line too short")
        
        if len(body) < 100:
            reasons.append("Email body too short")
        
        if len(body) > 2000:
            reasons.append("Email body too long")
        
        if not reasons:
            return "Email looks good! No major spam indicators found."
        
        return "\n- " + "\n- ".join(reasons)


class AIPersonalizer:
    """AI-powered email personalization engine"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4", temperature: float = 0.7, api_base: str = None):
        self.model = model
        self.temperature = temperature
        
        # Get API key from environment if not provided
        if api_key is None:
            api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key:
            logger.warning("No API key provided. AI personalization will be limited.")
            self.client = None
        else:
            if OpenAI is None:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
            
            # Create client with custom base URL if provided (for GitHub Models API)
            if api_base:
                self.client = OpenAI(api_key=api_key, base_url=api_base)
                logger.info(f"AI client initialized with custom endpoint: {api_base}")
            else:
                self.client = OpenAI(api_key=api_key)
        
        self.spam_checker = SpamScoreChecker()
    
    def _fill_template_variables(self, template: str, lead_data: Dict) -> str:
        """Fill template variables with lead data"""
        result = template
        
        # Replace all {{variable}} placeholders
        for key, value in lead_data.items():
            placeholder = f"{{{{{key}}}}}"
            if placeholder in result:
                result = result.replace(placeholder, str(value))
        
        return result
    
    def _select_random_variation(self, variations: List[str], lead_data: Dict) -> str:
        """Select random variation and fill with lead data"""
        selected = random.choice(variations)
        return self._fill_template_variables(selected, lead_data)
    
    def personalize_with_ai(self, lead_data: Dict, template_body: str, 
                           context: str = "") -> str:
        """
        Use AI to enhance personalization beyond template variables
        """
        if not self.client:
            logger.warning("No AI client available. Using template only.")
            return template_body
        
        prompt = f"""You are an expert at writing personalized B2B outreach emails.

Lead Information:
{json.dumps(lead_data, indent=2)}

Email Template:
{template_body}

{context}

Task: Create a highly personalized version of this email for this specific lead.
- Use their specific pain point, company, and recent activity
- Make it feel natural and conversational, not robotic
- Keep it concise (under 200 words)
- Avoid spam trigger words
- Do NOT use placeholder brackets like {{variable}}
- Write as if you're one professional reaching out to another

Return ONLY the email body, no subject line, no signatures."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional email copywriter specializing in B2B outreach."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=500
            )
            
            personalized_body = response.choices[0].message.content.strip()
            logger.info(f"AI personalized email for {lead_data.get('email')}")
            return personalized_body
            
        except Exception as e:
            logger.error(f"AI personalization failed: {e}")
            return template_body
    
    def improve_content_for_spam(self, subject: str, body: str, 
                                spam_score: float, spam_reasons: str) -> Tuple[str, str]:
        """
        Use AI to rewrite email content to reduce spam score
        
        Returns:
            Tuple of (improved_subject, improved_body)
        """
        if not self.client:
            logger.warning("No AI client available. Cannot improve content.")
            return subject, body
        
        prompt = f"""You are an expert at writing professional, deliverable B2B emails.

The following email has a spam score of {spam_score}/100 (lower is better).

Current Email:
Subject: {subject}

Body:
{body}

Spam Issues Detected:
{spam_reasons}

Task: Rewrite this email to reduce the spam score while maintaining the message.

Guidelines:
1. Remove or replace spam trigger words
2. Make it more conversational and natural
3. Reduce excessive punctuation (!, ?)
4. Keep it professional but friendly
5. Maintain the core message and value proposition
6. Keep length reasonable (150-250 words)
7. Ensure personalization remains

Return in this EXACT format:
SUBJECT: [improved subject line]
BODY: [improved email body]"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert email deliverability consultant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=600
            )
            
            improved_text = response.choices[0].message.content.strip()
            
            # Parse the response
            lines = improved_text.split('\n')
            new_subject = subject
            new_body = body
            
            for i, line in enumerate(lines):
                if line.startswith('SUBJECT:'):
                    new_subject = line.replace('SUBJECT:', '').strip()
                elif line.startswith('BODY:'):
                    # Everything after BODY: is the body
                    new_body = '\n'.join(lines[i:]).replace('BODY:', '').strip()
                    break
            
            logger.info(f"AI improved email - Original score: {spam_score}")
            return new_subject, new_body
            
        except Exception as e:
            logger.error(f"AI improvement failed: {e}")
            return subject, body
    
    def optimize_email_for_deliverability(self, lead_data: Dict, template: Dict,
                                         target_spam_score: float = 20,
                                         max_iterations: int = 3) -> Tuple[str, str, float]:
        """
        AI-Powered Spam Optimizer (Approach 3)
        
        Generates email and iteratively improves it using AI until spam score is acceptable.
        
        Args:
            lead_data: Recipient data
            template: Email template
            target_spam_score: Target score to achieve (default: 20)
            max_iterations: Maximum improvement attempts (default: 3)
        
        Returns:
            Tuple of (subject, body, final_spam_score)
        """
        logger.info(f"🎯 Starting AI spam optimization for {lead_data.get('email')}")
        
        # Initial generation
        subject, body, spam_score = self.generate_email(lead_data, template, use_ai=True)
        
        iteration = 0
        while spam_score > target_spam_score and iteration < max_iterations:
            iteration += 1
            logger.info(f"📊 Iteration {iteration}: Spam score {spam_score:.1f} (target: {target_spam_score})")
            
            # Get detailed reasons
            spam_reasons = self.spam_checker.get_spam_reasons(subject, body)
            logger.info(f"Spam issues:\n{spam_reasons}")
            
            # Ask AI to improve
            logger.info(f"🤖 Asking AI to improve content...")
            improved_subject, improved_body = self.improve_content_for_spam(
                subject, body, spam_score, spam_reasons
            )
            
            # Calculate new spam score
            new_spam_score = self.spam_checker.calculate_spam_score(
                improved_subject, improved_body
            )
            
            # Check if improvement was successful
            if new_spam_score < spam_score:
                logger.info(f"✅ Improvement successful! {spam_score:.1f} → {new_spam_score:.1f}")
                subject = improved_subject
                body = improved_body
                spam_score = new_spam_score
            else:
                logger.warning(f"⚠️  AI iteration didn't improve score. Keeping previous version.")
                break
        
        if spam_score <= target_spam_score:
            logger.info(f"🎉 Optimization complete! Final score: {spam_score:.1f}")
        else:
            logger.warning(f"⚠️  Reached max iterations. Final score: {spam_score:.1f}")
        
        return subject, body, spam_score
    
    def generate_email(self, lead_data: Dict, template: Dict, 
                      use_ai: bool = True) -> Tuple[str, str, float]:
        """
        Generate complete personalized email (subject + body)
        
        Returns:
            Tuple of (subject, body, spam_score)
        """
        # Select random subject variation
        subject_variations = template.get('subject_variations', ['Hello'])
        subject = self._select_random_variation(subject_variations, lead_data)
        
        # Get body template
        body_template = template.get('body', '')
        
        # Select random variations for opening, value_prop, closing (if they exist)
        opening_variations = template.get('opening_variations', [])
        value_prop_variations = template.get('value_proposition_variations', [])
        closing_variations = template.get('closing_variations', [])
        
        # Only use variations if they're provided
        if opening_variations:
            opening = self._select_random_variation(opening_variations, lead_data)
            body_template = body_template.replace('{{opening_line}}', opening)
        
        if value_prop_variations:
            value_prop = self._select_random_variation(value_prop_variations, lead_data)
            body_template = body_template.replace('{{value_proposition}}', value_prop)
        
        if closing_variations:
            closing = self._select_random_variation(closing_variations, lead_data)
            body_template = body_template.replace('{{closing_line}}', closing)
        
        # Fill remaining template variables
        body = self._fill_template_variables(body_template, lead_data)
        
        # Use AI to enhance personalization if enabled
        if use_ai and self.client:
            body = self.personalize_with_ai(lead_data, body)
        
        # Calculate spam score
        spam_score = self.spam_checker.calculate_spam_score(subject, body)
        
        logger.info(f"Generated email for {lead_data.get('email')} - Spam score: {spam_score}")
        
        return subject, body, spam_score
    
    def check_and_regenerate(self, lead_data: Dict, template: Dict, 
                            max_spam_score: float = 30, max_retries: int = 3,
                            use_ai_optimizer: bool = True) -> Tuple[str, str, float]:
        """
        Generate email and optimize if spam score is too high
        
        Args:
            lead_data: Recipient data
            template: Email template
            max_spam_score: Maximum acceptable spam score
            max_retries: Maximum regeneration attempts (ignored if use_ai_optimizer=True)
            use_ai_optimizer: Use AI-powered optimizer (recommended)
        
        Returns:
            Tuple of (subject, body, spam_score)
        """
        if use_ai_optimizer and self.client:
            # Use AI-Powered Optimizer (Approach 3)
            logger.info("Using AI-Powered Spam Optimizer")
            return self.optimize_email_for_deliverability(
                lead_data, template, 
                target_spam_score=max_spam_score,
                max_iterations=max_retries
            )
        else:
            # Fallback: Simple regeneration
            logger.info("Using simple regeneration (AI optimizer disabled)")
            for attempt in range(max_retries):
                subject, body, spam_score = self.generate_email(lead_data, template)
                
                if spam_score <= max_spam_score:
                    logger.info(f"Email passed spam check (score: {spam_score})")
                    return subject, body, spam_score
                
                logger.warning(f"Email failed spam check (score: {spam_score}). Regenerating... (attempt {attempt + 1}/{max_retries})")
            
            # Return last attempt even if it failed
            logger.error(f"Could not generate email with acceptable spam score after {max_retries} attempts")
            return subject, body, spam_score


def test_personalizer():
    """Test the personalization engine"""
    logging.basicConfig(level=logging.INFO)
    
    # Sample lead data
    lead = {
        'id': 1,
        'email': 'john.doe@example.com',
        'first_name': 'John',
        'last_name': 'Doe',
        'company': 'Acme Corp',
        'job_title': 'Marketing Director',
        'industry': 'Technology',
        'pain_point': 'struggling with lead generation',
        'recent_activity': 'posted about marketing automation on LinkedIn',
        'company_size': '50-100 employees'
    }
    
    # Sample template
    template = {
        'subject_variations': [
            'Quick question about {{company}}',
            'Thoughts on {{pain_point}}?'
        ],
        'body': 'Hi {{first_name}},\n\n{{opening_line}}\n\nI noticed {{company}} is {{pain_point}}.\n\n{{value_proposition}}\n\n{{closing_line}}\n\nBest,\nTest Sender',
        'opening_variations': [
            'Hope this email finds you well!',
            'I came across {{company}} recently.'
        ],
        'value_proposition_variations': [
            'We help companies like yours increase outreach by 3x.',
            'Our platform saves teams 10+ hours per week.'
        ],
        'closing_variations': [
            'Would love to chat!',
            'Let me know your thoughts.'
        ]
    }
    
    # Test without AI (template only)
    personalizer = AIPersonalizer(api_key=None)
    subject, body, spam_score = personalizer.generate_email(lead, template, use_ai=False)
    
    print("=" * 60)
    print("GENERATED EMAIL (Template Only)")
    print("=" * 60)
    print(f"Subject: {subject}")
    print(f"Spam Score: {spam_score}")
    print(f"\n{body}")
    print("=" * 60)
    
    # Test spam score checker
    print("\nSPAM SCORE TESTS:")
    print(f"Good email score: {SpamScoreChecker.calculate_spam_score('Quick question', body)}")
    print(f"Spammy email score: {SpamScoreChecker.calculate_spam_score('FREE URGENT CLICK NOW!!!', 'ACT NOW FREE MONEY GUARANTEE 100%!!!')}")


if __name__ == "__main__":
    test_personalizer()
