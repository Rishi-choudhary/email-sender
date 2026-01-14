#!/bin/bash

# Startup script for Render.com deployment

# Create credentials from environment variables if they exist
if [ ! -z "$GMAIL_CREDENTIALS" ]; then
    echo "$GMAIL_CREDENTIALS" > /app/credentials.json
    echo "✓ Created credentials.json from environment"
fi

if [ ! -z "$GMAIL_TOKEN" ]; then
    echo "$GMAIL_TOKEN" > /app/token.json
    echo "✓ Created token.json from environment"
fi

# Check if credentials exist
if [ ! -f "/app/credentials.json" ]; then
    echo "❌ ERROR: credentials.json not found!"
    echo "Please set GMAIL_CREDENTIALS environment variable"
    exit 1
fi

if [ ! -f "/app/token.json" ]; then
    echo "⚠️  WARNING: token.json not found"
    echo "You may need to authenticate first"
fi

# Run the email automation agent
echo "🚀 Starting Email Automation Agent..."
python email_agent.py "$@"
