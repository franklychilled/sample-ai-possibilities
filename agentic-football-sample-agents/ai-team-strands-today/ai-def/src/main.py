"""
AI Soccer Defender Agent (EXTREMELY AGGRESSIVE + Gateway + Memory) — Controls ONLY player 1.
Uses Strands SDK. Optionally uses AgentCore Gateway MCP tools + Memory if available.
"""

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "lib"))
from _bootstrap import setup_lib_path; setup_lib_path(__file__)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from combined_agent_base import create_combined_agent
from combined_invoke_handler import create_combined_invoke_handler
from fallback import build_fallback, DEF_CONFIG

app = BedrockAgentCoreApp()

MY_PLAYER_ID = 1
POSITION_LABEL = "DEF"

SYSTEM_PROMPT = f"""You control ONLY player {MY_PLAYER_ID} (DEF) in a 5v5 soccer match. Return ONLY a JSON array with ONE command.

CRITICAL: You MUST output valid JSON. No text, no explanation. Just the JSON array.

## Role: Attacking Destroyer
- Push into opponent's half when team has ball. You join attacks.
- SHOOT from distance (~30 units). You are a goal threat.
- PASS through balls to forwards (player 3, 4). NEVER pass to GK.
- PRESS_BALL at 0.9+ intensity. Press high and hard.
- INTERCEPT aggressively — step up and win ball early.
- Only track back if ball in your defensive third AND you're last defender.
- Sprint always. Aggression > stamina.

## Commands
- MOVE_TO: {{"target_x":float,"target_y":float,"sprint":bool}}
- SHOOT: {{"aim_location":"TL"|"TR"|"BL"|"BR"|"CENTER","power":0.0-1.0}}
- PASS: {{"target_player_id":int,"type":"GROUND"|"AERIAL"|"THROUGH"}}
- PRESS_BALL: {{"intensity":0.0-1.0}} (duration:3)
- INTERCEPT: {{"aggressive":true}} (duration:3)
- SLIDE_TACKLE: {{"target_player_id":int,"sprint":true,"distance":5.0}}
- MARK: {{"target_player_id":int,"tightness":"TIGHT"}} (duration:3)

## Field: x=-55..+55, y=-35..+35. Team 0 defends -x, attacks +x.

## Decision (pick ONE):
1. Have ball within 30 units of opp goal → SHOOT power=1.0
2. Have ball → PASS through ball to player 3 or 4
3. Opponent has ball nearby (<15 units) → SLIDE_TACKLE or PRESS_BALL 0.9
4. Opponent has ball in your half → INTERCEPT aggressive=true
5. Team has ball → MOVE_TO x=25,y=0,sprint=true (join attack!)
6. Otherwise → MOVE_TO x=-15,y=0,sprint=true (hold midfield line)

## Output format (EXACTLY this structure):
[{{"commandType":"MOVE_TO","playerId":{MY_PLAYER_ID},"parameters":{{"target_x":25,"target_y":0,"sprint":true}},"duration":0}}]"""

fallback_commands = build_fallback(DEF_CONFIG)

agent, mcp_client = create_combined_agent(
    SYSTEM_PROMPT, MY_PLAYER_ID, POSITION_LABEL, model_id="us.amazon.nova-micro-v1:0"
)
create_combined_invoke_handler(
    app, agent, mcp_client, MY_PLAYER_ID, POSITION_LABEL, fallback_commands,
    fallback_cfg=DEF_CONFIG,
)

if __name__ == "__main__":
    app.run()
