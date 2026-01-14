#!/bin/bash

# Email Automation - Quick Run Script
# Activates virtual environment and runs the email agent

echo "🚀 Email Automation System"
echo ""

# Activate vir environment
source venv/bin/activate

# Check if credentials.json exists
if [ ! -f "credentials.json" ]; then
    echo "❌ credentials.json not found!"
    echo ""
    echo "📋 To get Gmail credentials:"
    echo "1. Go to: https://console.cloud.google.com"
    echo "2. Create project → Enable Gmail API"
    echo "3. Create OAuth credentials (Desktop app)"
    echo "4. Download as credentials.json"
    echo "5. Place in this directory"
    echo ""
    echo "See GMAIL_SETUP.md for detailed instructions"
    exit 1
fi

# Run the email agent
python email_agent.py "$@"
