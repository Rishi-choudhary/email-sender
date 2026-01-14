# 🚀 AI Email Automation System

Intelligent email automation system that sends personalized emails at scale without getting flagged as spam. Uses AI for personalization, Gmail API for sending, and smart rate limiting to mimic human behavior.

## ✨ Features

- **🤖 AI Personalization**: Generates unique, contextual emails using GPT-4/OpenAI
- **📧 Gmail API Integration**: OAuth2 authenticated, automatic SPF/DKIM
- **⏱️ Smart Rate Limiting**: Random 2-5 min delays, business hours only
- **🛡️ Spam Prevention**: Built-in spam score checking (keeps <30/100)
- **📊 Progress Tracking**: SQLite database tracks all sends, errors, bounces
- **🔄 Error Recovery**: Automatic retry logic with exponential backoff
- **🎯 Template Variations**: Multiple subject/body variations to avoid patterns

## 🏗️ Architecture

```
JSON Leads → AI Personalization → Gmail API → Email Sent
                ↓                      ↓
          Spam Checker          Progress Tracker
```

## 📋 Prerequisites

1. **Google Cloud Project** with Gmail API enabled
2. **OAuth2 Credentials** (Desktop app type) → Download as `credentials.json`
3. **Python 3.10+**
4. **OpenAI API Key** (optional, for AI personalization)

## 🚀 Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set OpenAI API key (optional but recommended)
export OPENAI_API_KEY='your-api-key-here'
```

### 2. Gmail API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project
3. Enable **Gmail API**
4. Create **OAuth2 credentials** (Application type: Desktop app)
5. Download credentials as `credentials.json`
6. Place `credentials.json` in the project directory

### 3. Configuration

Edit `config.yaml` to customize:
- Sending delays (default: 2-5 minutes)
- Business hours (default: 9 AM - 5 PM)
- Max spam score threshold (default: 30)
- AI model settings

Edit `email_templates.json` to customize:
- Email templates
- Subject line variations
- Sender information

### 4. Prepare Your Leads

Create a JSON file with your leads (or use `sample_leads.json` as template):

```json
[
  {
    "id": 1,
    "email": "prospect@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "company": "Acme Corp",
    "job_title": "Marketing Director",
    "industry": "Technology",
    "pain_point": "struggling with lead generation",
    "recent_activity": "posted about marketing automation",
    "company_size": "50-100 employees"
  }
]
```

### 5. Test Run (Dry Run)

```bash
# Test without actually sending emails
python email_agent.py --leads sample_leads.json --dry-run
```

### 6. Send Real Emails

```bash
# Send to real leads
python email_agent.py --leads your_leads.json --campaign "My Campaign"
```

## 📊 Usage Examples

### Basic Send
```bash
python email_agent.py --leads my_leads.json
```

### Dry Run (Test)
```bash
python email_agent.py --leads my_leads.json --dry-run
```

### Custom Campaign Name
```bash
python email_agent.py --leads my_leads.json --campaign "Q1_Outreach"
```

### Custom Config
```bash
python email_agent.py --leads my_leads.json --config my_config.yaml
```

## 🛡️ Anti-Spam Strategy

The system uses multiple techniques to avoid spam detection:

### 1. **Sending Pattern**
- ✅ Random delays: 2-5 minutes between emails
- ✅ Business hours only: 9 AM - 5 PM (configurable)
- ✅ Occasional extended pauses (10% chance of 2x delay)
- ✅ Gradual sending: 100-200 emails over 6-10 hours

### 2. **Content Variation**
- ✅ AI generates unique emails (not copy-paste)
- ✅ Multiple subject line variations
- ✅ Different opening/closing lines
- ✅ Personalized based on recipient data

### 3. **Email Quality**
- ✅ Spam score checker (max 30/100)
- ✅ HTML + plain text versions (multipart)
- ✅ No spam trigger words
- ✅ Proper email structure and headers

### 4. **Gmail API Authentication**
- ✅ OAuth2 authenticated
- ✅ Automatic SPF/DKIM signing
- ✅ Sends from your verified Gmail account

## 📁 Project Structure

```
email-sender/
├── email_agent.py           # Main orchestrator
├── ai_personalizer.py       # AI personalization engine
├── gmail_api.py             # Gmail API integration
├── database.py              # Progress tracking database
├── config.yaml              # Configuration
├── email_templates.json     # Email templates
├── sample_leads.json        # Example leads structure
├── requirements.txt         # Python dependencies
├── credentials.json         # Gmail OAuth2 credentials (YOU provide)
└── README.md               # This file
```

## 🔧 Configuration Options

### `config.yaml`

```yaml
sending:
  min_delay: 120              # Min delay (seconds)
  max_delay: 300              # Max delay (seconds)
  business_hours_only: true   # Only send during business hours
  start_hour: 9               # Business hours start
  end_hour: 17                # Business hours end

ai:
  provider: 'openai'          # AI provider
  model: 'gpt-4'              # Model to use
  temperature: 0.7            # Creativity level

spam_filter:
  enabled: true
  max_spam_score: 30          # Max acceptable spam score
```

## 📊 Tracking & Analytics

All emails are tracked in `email_tracking.db` (SQLite):

- ✅ Sent emails with timestamps
- ✅ Spam scores
- ✅ Errors and retries
- ✅ Campaign statistics

View logs: `email_automation.log`

## ⚠️ Important Notes

### Gmail Sending Limits
- **Standard Gmail**: ~500 emails/day
- **Google Workspace**: ~2,000 emails/day

The system automatically spreads sends over several hours to stay within limits.

### First-Time Use
1. **Test with small batch** (5-10 emails to yourself)
2. **Verify deliverability** (check inbox, not spam)
3. **Monitor first campaign** closely
4. **Scale gradually** (50 → 100 → 200)

### Gmail API Authentication
- First run will open browser for OAuth2 consent
- Token is saved to `token.json` for future use
- Token expires periodically, re-authentication may be needed

## 🧪 Testing

### Test Database
```bash
python database.py
```

### Test AI Personalization
```bash
python ai_personalizer.py
```

### Test Gmail API
```bash
python gmail_api.py
```

## 🎯 Best Practices

1. **Start Small**: Test with 5-10 emails to yourself first
2. **Monitor Spam Scores**: Check logs for high spam scores
3. **Personalize**: Ensure your JSON has good lead data
4. **Business Hours**: Enable business hours sending
5. **Warm Up**: If new domain, start with 10-20 emails/day for first week
6. **Quality Over Quantity**: Better 100 well-targeted emails than 1,000 generic ones

## 📈 Expected Performance

For 100-200 emails:
- **Duration**: 6-10 hours (average 8 hours)
- **Success Rate**: 95%+ (with good email addresses)
- **Spam Score**: <25 average
- **Deliverability**: 90%+ (inbox, not spam)

## 🆘 Troubleshooting

### "credentials.json not found"
→ Download OAuth2 credentials from Google Cloud Console

### "OpenAI API error"
→ Check `OPENAI_API_KEY` environment variable
→ Or set `api_key_env` in `config.yaml`

### "Gmail API quota exceeded"
→ You've hit the daily limit (500 emails)
→ Wait 24 hours or use Google Workspace account

### Emails going to spam
→ Check spam scores in logs
→ Reduce sending rate
→ Improve email content (less salesy)
→ Ensure SPF/DKIM configured on your domain

## 🔐 Security

- Never commit `credentials.json`, `token.json`, or API keys to git
- Use environment variables for sensitive data
- Keep `email_tracking.db` private (contains recipient data)

## 📝 License

This is a tool for legitimate B2B outreach. Use responsibly and in compliance with:
- CAN-SPAM Act
- GDPR (if applicable)
- Your email provider's terms of service

## 🤝 Support

For issues or questions, check:
1. Logs: `email_automation.log`
2. Database stats: Query `email_tracking.db`
3. Gmail quota: Check Google Cloud Console

---

**Built with ❤️ for intelligent, spam-free email automation**
