# 🚀 Quick Test - Send Real Emails Fast

## Important Notes:

### 1. **Dry Run vs Real Sending**

**Dry Run** (`--dry-run` flag):
- ✅ Tests the system
- ✅ Shows what emails would be sent
- ❌ **Does NOT actually send emails**
- Use for: Testing, previewing

**Real Sending** (no `--dry-run` flag):
- ✅ **Actually sends emails**
- ✅ Emails appear in your Gmail Sent folder
- ✅ Recipients receive the emails

### 2. **Speed Settings**

**Current settings** (in `config.yaml`):
```yaml
min_delay: 5    # 5 seconds
max_delay: 15   # 15 seconds
```

**For testing**: Fast delays (5-15 sec) ✅ Currently set!
**For real campaigns**: Slow delays (120-300 sec) to avoid spam flags

---

## 🎯 How to Send REAL Emails (Fast):

```bash
cd "/Users/rishi/email sender"
source venv/bin/activate

# Send real emails with fast delays (for testing)
python email_agent.py --leads sample_leads_shopify.json
```

**No `--dry-run` flag** = Real sending!

---

## ⚠️ Before Real Campaign:

1. **Test first**: Send to yourself
2. **Check spam folder**: Make sure emails land in inbox
3. **Increase delays**: Change to 120/300 in config.yaml
4. **Run campaign**: With your real leads.json

---

## 📊 What You'll See:

### During Dry Run:
```
[DRY RUN] Would send to contact@shopifyagency1.com
[DRY RUN] Subject: ...
```

### During Real Sending:
```
✅ Email sent to contact@shopifyagency1.com
```

And emails will appear in your **Gmail Sent** folder!

---

**Ready to test with real sending?** ✅ Config is updated for fast delays!
