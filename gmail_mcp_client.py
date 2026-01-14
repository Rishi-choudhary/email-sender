"""
MCP Client for Gmail Operations
Connects to Gmail MCP server and provides email sending capabilities
"""

import json
import logging
from typing import Dict, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

logger = logging.getLogger(__name__)


class GmailMCPClient:
    """Client for Gmail MCP server"""
    
    def __init__(self, server_script_path: str = "gmail_mcp_server.py"):
        self.server_script_path = server_script_path
        self.session = None
        self.client = None
        
    async def connect(self):
        """Connect to Gmail MCP server"""
        server_params = StdioServerParameters(
            command="python",
            args=[self.server_script_path],
            env=None
        )
        
        stdio_transport = await stdio_client(server_params)
        self.client, self.session = stdio_transport
        
        # Initialize the connection
        await self.session.initialize()
        
        logger.info("Connected to Gmail MCP server")
    
    async def send_email(self, to: str, subject: str, body: str, 
                        is_html: bool = False) -> Dict:
        """
        Send email via MCP server
        
        Args:
            to: Recipient email
            subject: Email subject  
            body: Email body
            is_html: Whether body is HTML
        
        Returns:
            Dict with send result
        """
        if not self.session:
            await self.connect()
        
        # Call send_email tool
        result = await self.session.call_tool(
            "send_email",
            arguments={
                "to": to,
                "subject": subject,
                "body": body,
                "is_html": is_html
            }
        )
        
        # Parse result
        if result.content and len(result.content) > 0:
            result_text = result.content[0].text
            return json.loads(result_text)
        
        return {"success": False, "error": "No response from server"}
    
    async def get_sending_quota(self) -> Dict:
        """Get Gmail sending quota"""
        if not self.session:
            await self.connect()
        
        result = await self.session.call_tool("get_sending_quota", arguments={})
        
        if result.content and len(result.content) > 0:
            result_text = result.content[0].text
            return json.loads(result_text)
        
        return {}
    
    async def close(self):
        """Close MCP connection"""
        if self.client:
            await self.client.__aexit__(None, None, None)
            logger.info("Disconnected from Gmail MCP server")


# Synchronous wrapper for easier use
class GmailMCP:
    """Synchronous wrapper for Gmail MCP client"""
    
    def __init__(self, server_script_path: str = "gmail_mcp_server.py"):
        self.client = GmailMCPClient(server_script_path)
        self._loop = None
    
    def _get_loop(self):
        """Get or create event loop"""
        import asyncio
        try:
            return asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop
    
    def send_email(self, to: str, subject: str, body: str, 
                   is_html: bool = False) -> Dict:
        """Send email (synchronous)"""
        loop = self._get_loop()
        return loop.run_until_complete(
            self.client.send_email(to, subject, body, is_html)
        )
    
    def get_sending_quota(self) -> Dict:
        """Get quota (synchronous)"""
        loop = self._get_loop()
        return loop.run_until_complete(self.client.get_sending_quota())
    
    def close(self):
        """Close connection (synchronous)"""
        loop = self._get_loop()
        loop.run_until_complete(self.client.close())


async def test_mcp_client():
    """Test the MCP client"""
    client = GmailMCPClient()
    
    try:
        # Connect
        await client.connect()
        print("✅ Connected to Gmail MCP server")
        
        # Get quota
        quota = await client.get_sending_quota()
        print(f"📊 Quota: {quota}")
        
        # Test send (to yourself)
        test_email = input("Enter your email to test (or press Enter to skip): ").strip()
        if test_email:
            result = await client.send_email(
                to=test_email,
                subject="Test from Gmail MCP Server",
                body="This is a test email sent via MCP server!",
                is_html=False
            )
            print(f"📧 Send result: {json.dumps(result, indent=2)}")
        
    finally:
        await client.close()
        print("✅ Test complete")


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_mcp_client())
