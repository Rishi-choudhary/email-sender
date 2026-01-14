"""
Gmail MCP Server
Provides MCP tools for email sending via Gmail API
"""

import asyncio
import json
import logging
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from gmail_api import GmailAPI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Gmail API
gmail_client = None

# Create MCP server instance
app = Server("gmail-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available Gmail tools"""
    return [
        Tool(
            name="send_email",
            description="Send an email via Gmail API",
            inputSchema={
                "type": "object",
                "properties": {
                    "to": {
                        "type": "string",
                        "description": "Recipient email address"
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email subject line"
                    },
                    "body": {
                        "type": "string",
                        "description": "Email body (plain text or HTML)"
                    },
                    "is_html": {
                        "type": "boolean",
                        "description": "Whether body is HTML formatted",
                        "default": False
                    }
                },
                "required": ["to", "subject", "body"]
            }
        ),
        Tool(
            name="get_sending_quota",
            description="Get Gmail sending quota information",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls"""
    global gmail_client
    
    # Initialize Gmail client if needed
    if gmail_client is None:
        logger.info("Initializing Gmail API client...")
        gmail_client = GmailAPI()
    
    if name == "send_email":
        # Extract arguments
        to = arguments.get("to")
        subject = arguments.get("subject")
        body = arguments.get("body")
        is_html = arguments.get("is_html", False)
        
        # Send email
        result = gmail_client.send_email(
            to=to,
            subject=subject,
            body=body,
            is_html=is_html
        )
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "get_sending_quota":
        quota = gmail_client.get_sending_quota()
        return [TextContent(
            type="text",
            text=json.dumps(quota, indent=2)
        )]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run the MCP server"""
    logger.info("Starting Gmail MCP Server...")
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
