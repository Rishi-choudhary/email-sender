# Quick Setup Guide

## 🚀 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Gmail API

**Option A: Quick Script (Recommended)**
1. Go to: https://console.cloud.google.com
2. Create new project → Enable Gmail API
3. Create credentials → OAuth 2.0 Client ID → Desktop app
4. Download as `credentials.json` → Place in this directory

**Option B: Detailed Steps**
- See README.md for full instructions

### 3. Set OpenAI API Key (Optional)
```bash
export OPENAI_API_KEY='your-key-here'
```

### 4. Test the System
```bash
# Dry run (no emails sent)
python email_agent.py --leads sample_leads.json --dry-run
```

### 5. Send Emails
```bash
# Real send
python email_agent.py --leads your_leads.json
```

## 📝 Prepare Your Leads JSON

Your JSON file should have this structure:

```json
[
  {
    "email": "prospect@example.com",
    "first_name": "John",
    "company": "Acme Corp",
    "job_title": "CEO",
    "pain_point": "need better outreach tools"
  }
]
```

All fields are optional except `email`, but more data = better personalization!

## ⚙️ Customize

1. **Edit `config.yaml`** for sending settings
2. **Edit `email_templates.json`** for your templates
3. **Update sender info** in `email_templates.json`

## 🎯 Usage

```bash
# Basic send
python email_agent.py --leads my_leads.json

# Test run (no actual emails)
python email_agent.py --leads my_leads.json --dry-run

# Named campaign
python email_agent.py --leads my_leads.json --campaign "Q1_Outreach"
```

## ✅ First-Time Checklist

- [ ] Installed dependencies (`pip install -r requirements.txt`)
- [ ] Downloaded `credentials.json` from Google Cloud Console
- [ ] Set OpenAI API key (optional but recommended)
- [ ] Tested with `--dry-run` flag
- [ ] Sent test email to yourself
- [ ] Verified email landed in inbox (not spam)
- [ ] Ready for real campaign!

## 🆘 Common Issues

**"credentials.json not found"**
→ Download from Google Cloud Console (see step 2)

**"No OpenAI API key"**
→ System still works! Just uses templates without AI enhancement
→ For AI: `export OPENAI_API_KEY='your-key'`

**Emails going to spam**
→ Check spam scores in logs
→ Start with smaller batches (10-20)
→ Improve personalization

## 📊 Monitor Progress

- **Logs**: Check `email_automation.log`
- **Database**: All sends tracked in `email_tracking.db`
- **Console**: Real-time progress updates

---

**You're ready to send! 🚀**

For full documentation, see `README.md`
