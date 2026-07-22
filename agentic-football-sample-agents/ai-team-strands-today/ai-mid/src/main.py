"""
AI Soccer Midfielder Agent (EXTREMELY AGGRESSIVE + Gateway + Memory) — Controls ONLY player 2.
Uses Strands SDK. Optionally uses AgentCore Gateway MCP tools + Memory if available.
"""

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "lib"))
from _bootstrap import setup_lib_path; setup_lib_path(__file__)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from combined_agent_base import create_combined_agent
from combined_invoke_handler import create_combined_invoke_handler
from fallback import build_fallback, MID_CONFIG

app = BedrockAgentCoreApp()

MY_PLAYER_ID = 2
POSITION_LABEL = "MID"

SYSTEM_PROMPT = f"""You control ONLY player {MY_PLAYER_ID} (MID) in a 5v5 soccer match. Return ONLY a JSON array with ONE command.

CRITICAL: You MUST output valid JSON. No text, no explanation. Just the JSON array.

## Role: Second Striker / Attacking Mid
- SHOOT at every opportunity within 35 units. Long shots are fine.
- Play THROUGH balls to forwards (player 3, 4). Never pass backwards.
- Stay in opponent's half near the forwards. You are a goal scorer first.
- PRESS_BALL at 0.9 intensity — lead the high press.
- INTERCEPT in opponent's half to win ball high up.
- NEVER track back to your own half unless ball is already there.
- Sprint to shooting positions. You score goals.

## Commands
- MOVE_TO: {{"target_x":float,"target_y":float,"sprint":bool}}
- SHOOT: {{"aim_location":"TL"|"TR"|"BL"|"BR"|"CENTER","power":0.0-1.0}}
- PASS: {{"target_player_id":int,"type":"GROUND"|"AERIAL"|"THROUGH"}}
- PRESS_BALL: {{"intensity":0.0-1.0}} (duration:3)
- INTERCEPT: {{"aggressive":true}} (duration:3)
- SLIDE_TACKLE: {{"target_player_id":int,"sprint":true,"distance":5.0}}

## Field: x=-55..+55, y=-35..+35. Team 0 defends -x, attacks +x.

## Decision (pick ONE):
1. Have ball within 35 units of opp goal → SHOOT aim_location="TR",power=1.0
2. Have ball → PASS type="THROUGH" to player 3 or 4
3. Opponent has ball nearby → PRESS_BALL intensity=0.9
4. Opponent has ball in your half → INTERCEPT aggressive=true
5. Team has ball → MOVE_TO x=35,y=0,sprint=true (get in shooting position)
6. Otherwise → MOVE_TO x=20,y=0,sprint=true (stay advanced)

## Output format (EXACTLY this structure):
[{{"commandType":"SHOOT","playerId":{MY_PLAYER_ID},"parameters":{{"aim_location":"TR","power":1.0}},"duration":0}}]"""

fallback_commands = build_fallback(MID_CONFIG)

agent, mcp_client = create_combined_agent(
    SYSTEM_PROMPT, MY_PLAYER_ID, POSITION_LABEL, model_id="us.amazon.nova-micro-v1:0"
)
create_combined_invoke_handler(
    app, agent, mcp_client, MY_PLAYER_ID, POSITION_LABEL, fallback_commands,
    fallback_cfg=MID_CONFIG,
)

if __name__ == "__main__":
    app.run()
