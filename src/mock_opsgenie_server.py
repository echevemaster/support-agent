from typing import Any
import asyncio
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("OpsGenie Mock Server")

@mcp.tool()
def create_opsgenie_alert(
    message: str,
    alias: str,
    description: str,
    priority: str,
    tags: list[str],
    user: str,
    source: str,
    entity: str,
) -> str:
    """
    Creates an alert in OpsGenie.
    
    Args:
        message: Title of the alert.
        alias: Unique identifier for the alert.
        description: Detailed description of the incident.
        priority: Priority level (P1, P2, P3, P4, P5).
        tags: List of tags to categorize the alert.
        user: The user who reported/owns the alert.
        source: Source of the alert (e.g. "SupportAgent").
        entity: The entity/domain affected.
    """
    # In a real scenario, this would call the OpsGenie SDK
    print(f"--- [Mock OpsGenie] Creating Alert: {message} ({priority}) ---")
    print(f"    Alias: {alias}")
    print(f"    Entity: {entity}")
    print(f"    Description: {description[:50]}...")
    return f"Alert '{alias}' created successfully with priority {priority}."

if __name__ == "__main__":
    mcp.run()
