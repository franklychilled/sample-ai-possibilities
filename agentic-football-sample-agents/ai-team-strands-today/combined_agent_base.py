"""Combined agent factory: Gateway MCP tools + AgentCore Memory.

Creates a Strands Agent that has:
- MCP tools from AgentCore Gateway (tactical analysis) — IF GATEWAY_URL is set
- AgentCore Memory session manager (cross-tick recall) — IF MEMORY_ID is set

Gracefully degrades: if Gateway or Memory are unavailable, creates a basic agent.
"""

import os
import sys
from strands import Agent
from strands.models import BedrockModel

# Optional imports — may not be available in all environments
_HAS_MCP = False
_HAS_MEMORY = False

try:
    from strands.tools.mcp.mcp_client import MCPClient
    from mcp.client.streamable_http import streamablehttp_client
    _HAS_MCP = True
except ImportError:
    pass

try:
    from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager
    from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig
    _HAS_MEMORY = True
except ImportError:
    pass


def _create_gateway_transport():
    """Build a Streamable HTTP transport pointing at the AgentCore Gateway."""
    gateway_url = os.environ.get("GATEWAY_URL")
    if not gateway_url:
        return None

    headers = {}
    access_token = os.environ.get("GATEWAY_ACCESS_TOKEN")
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    return streamablehttp_client(gateway_url, headers=headers)


def create_combined_agent(
    system_prompt: str,
    player_id: int,
    position_label: str,
    model_id: str = "us.amazon.nova-micro-v1:0",
) -> tuple:
    """Create a Strands Agent with optional Gateway MCP tools AND/OR AgentCore Memory.

    Gracefully degrades:
    - If GATEWAY_URL is set and reachable → adds MCP tools
    - If MEMORY_ID is set → adds Memory session manager
    - If neither is available → creates a basic agent (still works!)

    Returns:
      (agent, mcp_client_or_None) — caller must use `with mcp_client:` context
      when invoking the agent IF mcp_client is not None.
    """
    model = BedrockModel(model_id=model_id)
    tools = []
    mcp_client = None
    session_manager = None

    # --- Memory setup (optional) ---
    memory_id = os.environ.get("MEMORY_ID")
    team_id = os.environ.get("TEAM_ID", "default-team")

    if memory_id and _HAS_MEMORY:
        try:
            session_manager = AgentCoreMemorySessionManager(
                agentcore_memory_config=AgentCoreMemoryConfig(
                    memory_id=memory_id,
                    session_id=f"match-{team_id}-{position_label}",
                    actor_id=f"{team_id}-{position_label}",
                ),
                region_name=os.environ.get("AWS_DEFAULT_REGION"),
            )
            print(f"[{position_label}] Memory enabled: {memory_id}", file=sys.stderr)
        except Exception as e:
            print(f"[{position_label}] Memory setup failed (continuing without): {e}", file=sys.stderr)
            session_manager = None

    # --- Gateway MCP setup (optional) ---
    gateway_url = os.environ.get("GATEWAY_URL")

    if gateway_url and _HAS_MCP:
        try:
            mcp_client = MCPClient(_create_gateway_transport)
            with mcp_client:
                tools = mcp_client.list_tools_sync()
            print(f"[{position_label}] Gateway enabled: {len(tools)} tools loaded", file=sys.stderr)
        except Exception as e:
            print(f"[{position_label}] Gateway setup failed (continuing without): {e}", file=sys.stderr)
            mcp_client = None
            tools = []

    # --- Create agent with whatever capabilities are available ---
    agent_kwargs = {
        "model": model,
        "system_prompt": system_prompt,
    }

    if tools:
        agent_kwargs["tools"] = tools
    if session_manager:
        agent_kwargs["session_manager"] = session_manager

    agent = Agent(**agent_kwargs)

    return agent, mcp_client
