"""Invoke handler for Combined (Gateway + Memory) agents.

Wraps the agent call inside the MCPClient context manager (if available)
so Gateway tools are accessible during invocation.
Memory is handled by the session manager automatically.

Gracefully degrades: if mcp_client is None, invokes agent without MCP context.
"""

import json
from typing import Callable
from strands import Agent

from parsing import parse_commands
from state import summarize_state
from fallback import FallbackConfig, build_last_resort


def create_combined_invoke_handler(
    app,
    agent: Agent,
    mcp_client,  # MCPClient or None
    my_player_id: int,
    position_label: str,
    fallback_fn: Callable[[dict, int, int], list[dict]],
    fallback_cfg: FallbackConfig,
):
    """Register the @app.entrypoint handler with optional Gateway MCP context + Memory."""
    log = app.logger
    last_resort = build_last_resort(fallback_cfg, my_player_id)

    @app.entrypoint
    async def invoke(payload, context):
        try:
            prompt = payload.get("prompt", "{}")
            prompt_data = json.loads(prompt) if isinstance(prompt, str) else prompt

            game_state = prompt_data.get("gameState", {})
            team_id = prompt_data.get("teamId", 0)

            # Honor myPlayers from payload if present, otherwise use configured player ID
            my_players = prompt_data.get("myPlayers", [my_player_id])
            effective_pid = my_players[0] if my_players else my_player_id

            state_summary = summarize_state(
                game_state, team_id, effective_pid, position_label
            )
            log.info(f"{position_label} combined agent invoked for team {team_id}, controlling player {effective_pid}")

            # Use MCP client context if available, otherwise invoke directly
            if mcp_client is not None:
                try:
                    with mcp_client:
                        response = agent(state_summary)
                except Exception as mcp_err:
                    log.warn(f"MCP context failed ({mcp_err}), invoking without tools")
                    response = agent(state_summary)
            else:
                response = agent(state_summary)

            response_text = str(response)

            commands = parse_commands(response_text, team_id, effective_pid)

            if commands:
                log.info(f"LLM returned {len(commands)} commands: "
                         f"{[c.get('commandType') for c in commands]}")
                yield json.dumps(commands)
            else:
                log.warn(f"LLM parse failed, using fallback. Response: {response_text[:200]}")
                commands = fallback_fn(game_state, team_id, effective_pid)
                yield json.dumps(commands)

        except Exception as e:
            log.error(f"{position_label} combined agent error: {e}")
            try:
                prompt_data = json.loads(payload.get("prompt", "{}"))
                team_id = prompt_data.get("teamId", 0)
                my_players = prompt_data.get("myPlayers", [my_player_id])
                effective_pid = my_players[0] if my_players else my_player_id
                commands = fallback_fn(
                    prompt_data.get("gameState", {}), team_id, effective_pid,
                )
                yield json.dumps(commands)
            except Exception:
                cmd = dict(last_resort)
                cmd["teamId"] = 0
                yield json.dumps([cmd])

    return invoke
