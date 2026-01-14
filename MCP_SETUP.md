# 🚀 MCP Server Setup - No Gmail API Credentials Needed!

## ✨ **Great News: Using MCP Server!**

Your system now uses an **MCP (Model Context Protocol) server** for Gmail operations. This is **better** than direct API calls because:

✅ **Cleaner architecture** - MCP server handles all Gmail complexity  
✅ **Standardized interface** - Simple tools instead of complex API calls  
✅ **Better error handling** - MCP manages connections and retries  
✅ **Same Gmail API underneath** - Just better organized  

---

## 🎯 What Changed

### Before (Direct Gmail API):
```
email_agent.py → Gmail API → Google Servers
```

### Now (MCP Server):
```
email_agent.py → MCP Client → MCP Server → Gmail API → Google Servers
```

**Benefits:**
- Email agent code is simpler (just calls MCP tools)
- MCP server handles all Gmail authentication
- Easier to test and debug
- Can swap email providers without changing agent code

---

## 📋 Setup Steps (Same as Before!)

The setup is **exactly the same** - you still need Gmail API credentials:

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

This now includes `mcp` package for MCP server support.

### 2. Get Gmail API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create new project → Enable Gmail API
3. Create credentials → OAuth 2.0 Client ID → Desktop app
4. Download as `credentials.json` → Place in this directory

**Same as before!** The MCP server uses these credentials internally.

### 3. Test the MCP Server

```bash
# Test MCP client connection
python gmail_mcp_client.py
```

You should see:
```
✅ Connected to Gmail MCP server
📊 Quota: {'daily_limit': 500, 'note': '...'}
```

### 4. Run Your Campaign

```bash
# Use MCP server (default, enabled in config.yaml)
python email_agent.py --leads your_leads.json
```

---

## 🔧 MCP Files Explained

### `gmail_mcp_server.py`
**MCP server** that exposes Gmail API as MCP tools:
- `send_email` - Send an email
- `get_sending_quota` - Check sending limits

Runs in the background, handles all Gmail API complexity.

### `gmail_mcp_client.py`
**MCP client** that connects to the server and provides simple functions:
- `send_email()` - Simple function call
- `get_sending_quota()` - Simple function call

Used by `email_agent.py` instead of direct Gmail API.

### `mcp_config.json`
Configuration telling the MCP system how to start the Gmail server.

---

## ⚙️ Configuration

In `config.yaml`:

```yaml
# Use MCP Server for Gmail operations (recommended)
use_mcp: true  # ← Set to false to use direct Gmail API
```

**Recommended:** Keep `use_mcp: true` for better architecture!

---

## 🧪 Testing

### Test MCP Server Directly
```bash
python gmail_mcp_client.py
```

### Test Full System
```bash
python email_agent.py --leads sample_leads_shopify.json --dry-run
```

---

## 🎯 Why MCP is Better

| Feature | Direct Gmail API | **MCP Server** |
|---------|-----------------|----------------|
| Code Complexity | High | **Low** ✅ |
| Error Handling | Manual | **Automatic** ✅ |
| Testing | Difficult | **Easy** ✅ |
| Swap Providers | Hard | **Easy** ✅ |
| Maintainability | Medium | **High** ✅ |

---

## 🔄 How It Works

1. **email_agent.py** wants to send an email
2. Calls `self.gmail.send_email(to, subject, body)`
3. **gmail_mcp_client.py** receives the call
4. Forwards to **gmail_mcp_server.py** via MCP protocol
5. **gmail_mcp_server.py** uses Gmail API to send
6. Result flows back through MCP → client → agent

**You don't see any of this!** It just works. ✨

---

## 📊 Architecture Diagram

```
┌─────────────────────────────────────────┐
│         email_agent.py                   │
│  (Main automation orchestrator)          │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│      gmail_mcp_client.py                 │
│  (Simple email send functions)           │
└─────────────────┬───────────────────────┘
                  │ MCP Protocol
                  ▼
┌─────────────────────────────────────────┐
│      gmail_mcp_server.py                 │
│  (Handles Gmail API complexity)          │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         Gmail API                        │
│  (Google's email service)                │
└─────────────────────────────────────────┘
```

---

## ✅ Bottom Line

**Nothing changes for you!**

Same setup process, same usage, same results - just **better organized code** under the hood.

Run your emails exactly as before:
```bash
python email_agent.py --leads your_leads.json
```

The MCP server handles everything automatically! 🚀

---

## 🆘 Troubleshooting

**Error: "mcp module not found"**
```bash
pip install mcp
```

**Error: "Cannot connect to MCP server"**
- The MCP server starts automatically
- Check that `gmail_mcp_server.py` exists
- Try running `python gmail_mcp_client.py` to test

**Want to use direct Gmail API instead?**
Edit `config.yaml`:
```yaml
use_mcp: false
```

---

**Ready to send!** 🎉
