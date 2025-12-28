import shutil
from langchain_mcp_adapters.client import MultiServerMCPClient
from contextlib import asynccontextmanager

class MCPClientManager:
    """
    Agnostic wrapper for managing MCP tool connections.
    Loads tools from configured servers.
    """
    def __init__(self):
        self.client = MultiServerMCPClient()
        
    async def connect_to_server(self, command: str, args: list[str]):
        """
        Connects to an MCP server via stdio.
        """
        # Ensure the executable path is absolute if it's a python script or system binary
        cmd_path = shutil.which(command) or command
            
        await self.client.connect_to_server(
            "opsgenie", # This name could be dynamic
            command=cmd_path,
            args=args
        )
        
    async def get_tools(self):
        """
        Returns the list of tools available from all connected servers.
        """
        return self.client.get_tools()

    async def cleanup(self):
        await self.client.__aexit__(None, None, None)
