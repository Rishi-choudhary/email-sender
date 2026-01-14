# 🚀 Quick Start Guide - Your Custom Email System

## ✅ System Configured!

Your email automation system is now configured with:
- ✅ **Custom Shopify Agency Template** (from email.txt)
- ✅ **GitHub Models API** (GPT-4o) for AI personalization
- ✅ **Smart rate limiting** (2-5 min delays)
- ✅ **Spam prevention** (score checking <30)

---

## 📧 Your Email Template

**Subject variations:**
- `{{company_name}} – quick question about your Shopify services`
- `{{company_name}} – question about {{primary_service}}`
- `Quick question about {{company_name}}'s Shopify work`
- `{{first_name}} – question about your {{primary_service}} services`

**Body:**
```
Hi {{first_name}},

I came across {{company_name}} on {{source}} while reviewing Shopify partners offering {{primary_service}}.

Quick question. Are you currently taking on new clients for {{primary_service}} or {{secondary_service}}?

I help Shopify agencies convert inbound interest into paid projects more consistently, with a clear first result delivered within 24 hours.

Here is what you receive in the first 24 hours:

• {{deliverable_1}}
• {{deliverable_2}}
• {{deliverable_3}}

Pricing is ${{price_usd}} flat. One time. No contract.

If you do not see value, you do not pay.

Open to a quick reply?

{{your_name}}
```

---

## 📝 Prepare Your Leads JSON

Your JSON file should have these fields:

```json
[
  {
    "email": "contact@agency.com",
    "first_name": "John",
    "company_name": "Agency Name",
    "source": "Shopify Partners Directory",
    "primary_service": "custom theme development",
    "secondary_service": "app integration"
  }
]
```

**Required fields:**
- `email` (required)
- `first_name` (highly recommended)
- `company_name` (highly recommended)

**Optional fields for better personalization:**
- `source` - Where you found them (e.g., "Shopify Partners Directory", "LinkedIn")
- `primary_service` - Main service they offer
- `secondary_service` - Secondary service they offer

---

## 🎯 Customize Your Offer

Edit `email_templates.json` to customize your deliverables and pricing:

```json
"sender_info": {
  "your_name": "Your Name",              ← Your name
  "deliverable_1": "Custom outreach strategy analysis",  ← First deliverable
  "deliverable_2": "3 qualified leads delivered",        ← Second deliverable
  "deliverable_3": "Conversion tracking setup",          ← Third deliverable
  "price_usd": "497"                     ← Your price
}
```

---

## 🚀 How to Use

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Gmail API
- Go to [Google Cloud Console](https://console.cloud.google.com)
- Create project → Enable Gmail API
- Create OAuth2 credentials (Desktop app)
- Download as `credentials.json`

### 3. Test with Dry Run
```bash
python email_agent.py --leads sample_leads_shopify.json --dry-run
```

### 4. Send Real Emails
```bash
python email_agent.py --leads your_leads.json --campaign "Shopify_Outreach"
```

---

## 🎨 AI Personalization

The AI will automatically:
- ✅ Make each email unique and natural
- ✅ Adjust tone based on recipient data
- ✅ Ensure no spam trigger words
- ✅ Keep spam score under 30

**Your GitHub Models API is already configured** in `config.yaml`!

---

## 📊 What Happens

For 100-200 emails:
- **Duration**: 6-10 hours (automatic spreading)
- **Pattern**: 2-5 min random delays between emails
- **Hours**: Only 9 AM - 5 PM (configurable)
- **Tracking**: All sends logged to `email_tracking.db`

---

## ⚙️ Configuration

### Adjust Sending Speed
Edit `config.yaml`:
```yaml
sending:
  min_delay: 120  # 2 minutes (decrease for faster)
  max_delay: 300  # 5 minutes (increase for slower)
```

### Change Business Hours
```yaml
sending:
  start_hour: 9   # Start at 9 AM
  end_hour: 17    # End at 5 PM
```

### Adjust Spam Threshold
```yaml
spam_filter:
  max_spam_score: 30  # Lower = stricter (20-40 recommended)
```

---

## 📈 Example Workflow

1. **Prepare leads** → `my_shopify_agencies.json` with 150 contacts
2. **Customize offer** → Edit deliverables in `email_templates.json`
3. **Test** → `python email_agent.py --leads my_shopify_agencies.json --dry-run`
4. **Send** → `python email_agent.py --leads my_shopify_agencies.json`
5. **Monitor** → Check `email_automation.log` for progress
6. **Results** → Query `email_tracking.db` for statistics

---

## 🛡️ Anti-Spam Features

Your system automatically:
- ✅ Uses random delays (not fixed intervals)
- ✅ Only sends during business hours
- ✅ Checks spam score before sending
- ✅ Creates unique emails (AI personalization)
- ✅ Uses Gmail API (automatic SPF/DKIM)
- ✅ Sends multipart emails (HTML + plain text)
- ✅ Stays under Gmail's 500/day limit

---

## 📊 Monitor Progress

### Real-time logs
```bash
tail -f email_automation.log
```

### Check status
```bash
# View sent emails
sqlite3 email_tracking.db "SELECT * FROM sent_emails;"

# Campaign stats
sqlite3 email_tracking.db "SELECT * FROM campaign_stats;"
```

---

## 🎯 Pro Tips

1. **Start small**: Test with 10-20 leads first
2. **Personalize**: More data in JSON = better AI personalization
3. **Monitor spam scores**: Check logs, aim for <25 average
4. **Warm up**: If new domain, start with 20-30 emails/day for 3 days
5. **Quality over quantity**: Well-targeted leads get better results

---

## ✅ You're Ready!

Everything is configured and ready to go. Just:
1. Add your `credentials.json`
2. Prepare your `leads.json`
3. Run the command!

**No manual work required after that!** 🚀

For detailed docs, see `README.md`
