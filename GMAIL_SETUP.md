# 📧 Gmail API Setup - Step-by-Step Guide

## 🎯 What You Need

Gmail API credentials (`credentials.json`) to allow the system to send emails through your Gmail account.

---

## 📋 Complete Setup Process

### Step 1: Go to Google Cloud Console

1. Open [Google Cloud Console](https://console.cloud.google.com)
2. Sign in with your Gmail account (the one you'll send emails from)

### Step 2: Create a New Project

1. Click **Select a project** (top left, next to "Google Cloud")
2. Click **NEW PROJECT** (top right)
3. Enter project name: `Email Automation` (or any name you like)
4. Click **CREATE**
5. Wait ~30 seconds for project to be created
6. Make sure the new project is selected (check top left)

### Step 3: Enable Gmail API

1. In the search bar at the top, type: `Gmail API`
2. Click on **Gmail API** in the results
3. Click **ENABLE** button
4. Wait for it to enable (~10 seconds)

### Step 4: Create OAuth Consent Screen

1. In the left sidebar, click **OAuth consent screen**
2. Select **External** (unless you have Google Workspace)
3. Click **CREATE**
4. Fill in the required fields:
   - **App name:** `Email Automation System`
   - **User support email:** Your email
   - **Developer contact:** Your email
5. Click **SAVE AND CONTINUE**
6. On "Scopes" page → Click **SAVE AND CONTINUE**
7. On "Test users" page → Click **ADD USERS**
   - Add your Gmail address
   - Click **ADD**
8. Click **SAVE AND CONTINUE**
9. Review and click **BACK TO DASHBOARD**

### Step 5: Create OAuth Credentials

1. In the left sidebar, click **Credentials**
2. Click **+ CREATE CREDENTIALS** (at the top)
3. Select **OAuth client ID**
4. Application type: Select **Desktop app**
5. Name: `Email Automation Client`
6. Click **CREATE**
7. You'll see a popup with your credentials
8. Click **DOWNLOAD JSON**

### Step 6: Save Credentials File

1. The downloaded file will be named something like:
   `client_secret_XXXXX.apps.googleusercontent.com.json`
2. **Rename it to:** `credentials.json`
3. **Move it to:** `/Users/rishi/email sender/credentials.json`

```bash
# If downloaded to Downloads folder:
mv ~/Downloads/client_secret_*.json "/Users/rishi/email sender/credentials.json"
```

---

## ✅ Verify Setup

Run this to test Gmail API connection:

```bash
cd "/Users/rishi/email sender"
python gmail_api.py
```

**What happens:**
1. Browser will open asking you to sign in
2. Sign in with your Gmail account
3. Click **Allow** to grant permissions
4. You'll see "Authentication successful"
5. A `token.json` file will be created

**Test sending an email:**
- The script will ask for your email
- Enter it and press Enter
- Check your inbox for the test email

---

## 🔐 Important Security Notes

### What Permissions Are Granted?

The app requests:
- **gmail.send** - Send emails on your behalf
- **gmail.readonly** - Read email metadata (for quota checking)

### Is This Safe?

✅ **Yes!** You're creating your own OAuth credentials
- Only YOUR app can use these credentials
- You control what the app does
- You can revoke access anytime at [myaccount.google.com/permissions](https://myaccount.google.com/permissions)

### Never Share These Files!

❌ **DO NOT** share publicly:
- `credentials.json` - Your OAuth client credentials
- `token.json` - Your access token

These are already in `.gitignore` to prevent accidental commits.

---

## 🆘 Troubleshooting

### Error: "Access blocked: Authorization Error"

**Solution:** Add yourself as a test user
1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Click **OAuth consent screen** (left sidebar)
3. Scroll to **Test users** section
4. Click **ADD USERS**
5. Add your Gmail address
6. Try running the script again

### Error: "The OAuth client was not found"

**Solution:** Make sure you selected the correct project
1. Check project name in top left of Google Cloud Console
2. Should be the project where you created credentials
3. Click **Select a project** and choose correct one

### Error: "credentials.json not found"

**Solution:** File in wrong location
```bash
# Check if file exists
ls "/Users/rishi/email sender/credentials.json"

# If not found, move it from Downloads
mv ~/Downloads/client_secret_*.json "/Users/rishi/email sender/credentials.json"
```

### Browser doesn't open for authentication

**Solution:** Copy the URL from terminal
1. Look for a URL in the terminal output
2. Copy and paste it into your browser
3. Complete authentication
4. Return to terminal

---

## 📊 After Setup

Once `credentials.json` is in place, you can run your email campaign:

```bash
# Test with dry run
python email_agent.py --leads sample_leads_shopify.json --dry-run

# Send real emails
python email_agent.py --leads your_leads.json
```

**First time running:**
- Browser will open for authentication (one-time)
- `token.json` will be created and saved
- Future runs will use the saved token (no browser needed)

**Token expires?**
- Token refreshes automatically
- If refresh fails, delete `token.json` and run again
- You'll sign in again (one-time)

---

## ✅ You're Done!

Gmail API is configured when:
- ✅ `credentials.json` exists in project folder
- ✅ `python gmail_api.py` runs successfully
- ✅ Test email is received in your inbox

**Ready to send emails!** 🚀

---

## 📚 Quick Reference

| File | Purpose | Location |
|------|---------|----------|
| `credentials.json` | OAuth client credentials | `/Users/rishi/email sender/` |
| `token.json` | Access token (auto-generated) | `/Users/rishi/email sender/` |

**Google Cloud Console:** [console.cloud.google.com](https://console.cloud.google.com)  
**Manage Permissions:** [myaccount.google.com/permissions](https://myaccount.google.com/permissions)

---

**Need help?** Check `email_automation.log` for detailed errors.
