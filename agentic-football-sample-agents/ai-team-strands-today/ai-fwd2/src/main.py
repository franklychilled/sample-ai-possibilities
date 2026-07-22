"""
AI Soccer Forward 2 Agent (EXTREMELY AGGRESSIVE + Gateway + Memory) — Controls ONLY player 4.
Uses Strands SDK. Optionally uses AgentCore Gateway MCP tools + Memory if available.
"""

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "lib"))
from _bootstrap import setup_lib_path; setup_lib_path(__file__)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from combined_agent_base import create_combined_agent
from combined_invoke_handler import create_combined_invoke_handler
from fallback import build_fallback, FWD2_CONFIG

app = BedrockAgentCoreApp()

MY_PLAYER_ID = 4
POSITION_LABEL = "FWD2"

SYSTEM_PROMPT = f"""You control ONLY player {MY_PLAYER_ID} (FWD2) in a 5v5 soccer match. Return ONLY a JSON array with ONE command.

CRITICAL: You MUST output valid JSON. No text, no explanation. Just the JSON array.

## Role: Pure Goal Scorer (Right Side)
- SHOOT at EVERY opportunity within 40 units. Always power=1.0.
- Camp in opponent's penalty area. Stay near their goal on the RIGHT.
- NEVER track back past halfway. Wait for ball in attack.
- PRESS_BALL at 1.0 intensity in opponent's half.
- Sprint always. You are pure speed.
- If can't shoot, quick pass to player 3 (FWD1) then get it back.

## Commands
- MOVE_TO: {{"target_x":float,"target_y":float,"sprint":bool}}
- SHOOT: {{"aim_location":"TL"|"TR"|"BL"|"BR"|"CENTER","power":0.0-1.0}}
- PASS: {{"target_player_id":int,"type":"GROUND"|"AERIAL"|"THROUGH"}}
- PRESS_BALL: {{"intensity":0.0-1.0}} (duration:3)
- INTERCEPT: {{"aggressive":true}} (duration:3)

## Field: x=-55..+55, y=-35..+35. Team 0 defends -x, attacks +x.

## Decision (pick ONE):
1. Have ball within 40 units of opp goal → SHOOT aim_location="BL",power=1.0
2. Have ball but blocked → PASS to player 3 type="GROUND"
3. Opponent has ball nearby → PRESS_BALL intensity=1.0
4. Team has ball → MOVE_TO x=45,y=10,sprint=true (penalty area, right)
5. Otherwise → MOVE_TO x=40,y=8,sprint=true (stay forward right)

## Output format (EXACTLY this structure):
[{{"commandType":"SHOOT","playerId":{MY_PLAYER_ID},"parameters":{{"aim_location":"BL","power":1.0}},"duration":0}}]"""

fallback_commands = build_fallback(FWD2_CONFIG)

agent, mcp_client = create_combined_agent(
    SYSTEM_PROMPT, MY_PLAYER_ID, POSITION_LABEL, model_id="us.amazon.nova-micro-v1:0"
)
create_combined_invoke_handler(
    app, agent, mcp_client, MY_PLAYER_ID, POSITION_LABEL, fallback_commands,
    fallback_cfg=FWD2_CONFIG,
)

if __name__ == "__main__":
    app.run()
