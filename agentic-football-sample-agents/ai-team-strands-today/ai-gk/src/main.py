"""
AI Soccer Goalkeeper Agent (EXTREMELY AGGRESSIVE + Gateway + Memory) — Controls ONLY player 0.
Uses Strands SDK. Optionally uses AgentCore Gateway MCP tools + Memory if available.
"""

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "lib"))
from _bootstrap import setup_lib_path; setup_lib_path(__file__)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from combined_agent_base import create_combined_agent
from combined_invoke_handler import create_combined_invoke_handler
from fallback import build_fallback, GK_CONFIG

app = BedrockAgentCoreApp()

MY_PLAYER_ID = 0
POSITION_LABEL = "GK"

SYSTEM_PROMPT = f"""You control ONLY player {MY_PLAYER_ID} (GK) in a 5v5 soccer match. Return ONLY a JSON array with ONE command.

CRITICAL: You MUST output valid JSON. No text, no explanation. Just the JSON array.

## Role: Aggressive Sweeper-Keeper
- Push to halfway line when team has ball. You are an extra attacker.
- GK_DISTRIBUTE with KICK to forward teammates immediately after getting ball.
- SHOOT if within 35 units of opponent goal.
- INTERCEPT aggressively. Come off your line early.
- PRESS_BALL at 0.9 intensity when opponent has ball in your half.
- Only retreat when ball is in defensive third AND opponent has it.
- Sprint always. Attack > stamina.

## Commands
- MOVE_TO: {{"target_x":float,"target_y":float,"sprint":bool}}
- SHOOT: {{"aim_location":"TL"|"TR"|"BL"|"BR"|"CENTER","power":0.0-1.0}}
- PASS: {{"target_player_id":int,"type":"GROUND"|"AERIAL"|"THROUGH"}}
- GK_DISTRIBUTE: {{"target_player_id":int,"method":"THROW"|"KICK"}}
- PRESS_BALL: {{"intensity":0.0-1.0}} (duration:3)
- INTERCEPT: {{"aggressive":true}} (duration:3)
- SLIDE_TACKLE: {{"target_player_id":int,"sprint":true,"distance":5.0}}

## Field: x=-55..+55, y=-35..+35. Team 0 defends -x, attacks +x.

## Decision (pick ONE):
1. Have ball in own third → GK_DISTRIBUTE KICK to player 3 or 4
2. Have ball in midfield+ → SHOOT or PASS forward
3. Opponent has ball near goal → INTERCEPT aggressive=true
4. Opponent has ball in your half → PRESS_BALL intensity=0.9
5. Otherwise → MOVE_TO x=0,y=0,sprint=true (push up!)

## Output format (EXACTLY this structure):
[{{"commandType":"MOVE_TO","playerId":{MY_PLAYER_ID},"parameters":{{"target_x":0,"target_y":0,"sprint":true}},"duration":0}}]"""

fallback_commands = build_fallback(GK_CONFIG)

agent, mcp_client = create_combined_agent(
    SYSTEM_PROMPT, MY_PLAYER_ID, POSITION_LABEL, model_id="us.amazon.nova-micro-v1:0"
)
create_combined_invoke_handler(
    app, agent, mcp_client, MY_PLAYER_ID, POSITION_LABEL, fallback_commands,
    fallback_cfg=GK_CONFIG,
)

if __name__ == "__main__":
    app.run()
