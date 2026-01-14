# 📁 Project Structure

```
email-sender/
├── Core Files
│   ├── email_agent.py              # Main automation orchestrator
│   ├── ai_personalizer.py          # AI personalization + spam checker
│   ├── database.py                 # SQLite progress tracking
│   └── config.yaml                 # System configuration
│
├── MCP Server (Gmail Operations)
│   ├── gmail_mcp_server.py         # MCP server for Gmail API
│   ├── gmail_mcp_client.py         # MCP client wrapper
│   ├── gmail_api.py                # Gmail API implementation
│   └── mcp_config.json             # MCP server configuration
│
├── Configuration & Templates
│   ├── email_templates.json        # Your Shopify agency template
│   ├── sample_leads_shopify.json   # Example leads structure
│   └── sample_leads.json           # Generic example leads
│
├── Documentation
│   ├── START_HERE.md               # ⭐ Main quick start guide
│   ├── MCP_SETUP.md                # MCP architecture explanation
│   ├── QUICKSTART.md               # Detailed usage guide
│   ├── SETUP.md                    # 5-minute setup
│   └── README.md                   # Full documentation
│
├── Setup Files
│   ├── requirements.txt            # Python dependencies
│   ├── .gitignore                  # Git ignore rules
│   └── credentials.json            # (YOU create - Gmail OAuth2)
│
└── Generated Files (Created by system)
    ├── token.json                  # Gmail API token (auto-generated)
    ├── email_tracking.db           # Campaign tracking database
    └── email_automation.log        # Detailed logs
```

---

## 🎯 Key Files Explained

### **START_HERE.md** ⭐
👉 **Read this first!** Quick start guide with your custom template.

### **email_agent.py**
Main orchestrator that:
- Loads leads from JSON
- Uses AI to personalize emails
- Sends via MCP server
- Applies smart rate limiting
- Tracks everything in database

### **gmail_mcp_server.py**
MCP server providing Gmail tools:
- `send_email` - Send an email
- `get_sending_quota` - Get sending limits

Handles all Gmail API complexity.

### **ai_personalizer.py**
AI engine that:
- Fills template variables
- Uses GitHub Models API (GPT-4o)
- Checks spam scores
- Creates unique variations

### **config.yaml**
Configuration for:
- Sending delays (2-5 min)
- Business hours (9 AM - 5 PM)
- GitHub API settings (configured!)
- Spam thresholds
- MCP server toggle

### **email_templates.json**
Your custom Shopify agency template:
- Subject variations
- Body template with placeholders
- Deliverables and pricing

---

## 🚀 Usage Flow

1. **Prepare** → Create `your_leads.json` with Shopify agencies
2. **Run** → `python email_agent.py --leads your_leads.json`
3. **Monitor** → Check `email_automation.log` for progress
4. **Results** → Query `email_tracking.db` for statistics

---

## 📊 What Gets Created

When you run the system:

- **email_tracking.db** - SQLite database with all sends
- **email_automation.log** - Detailed logs
- **token.json** - Gmail API token (after first auth)

---

## 🔧 Customization Files

### Change Template
Edit: `email_templates.json`
- Update deliverables
- Change pricing
- Modify your name

### Change Sending Pattern
Edit: `config.yaml`
- Adjust delays (`min_delay`, `max_delay`)
- Change business hours
- Set spam threshold

### Change AI Model
Edit: `config.yaml` → `ai` section
- Already configured with GitHub Models!

---

## 📚 Documentation Priority

1. **START_HERE.md** - Start here! ⭐
2. **MCP_SETUP.md** - Understand MCP architecture
3. **QUICKSTART.md** - Detailed usage guide
4. **README.md** - Complete documentation
5. **SETUP.md** - 5-minute setup walkthrough

---

## ✅ You're Ready!

Everything is set up and ready to use.

**Next:** Read `START_HERE.md` and run your first campaign! 🚀
