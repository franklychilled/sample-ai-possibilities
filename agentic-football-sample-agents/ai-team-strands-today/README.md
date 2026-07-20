# AI Team — Strands Today (Extremely Aggressive + Gateway + Memory)

This team combines **three** agent enhancement patterns into one ultimate squad:

1. **Extremely Aggressive Prompts** — Every player is attack-oriented with high-risk, high-reward behavior
2. **AgentCore Gateway (MCP Tools)** — Tactical analysis tools via MCP (shot evaluation, pass options, open space finder, defensive assignments)
3. **AgentCore Memory** — Cross-tick recall so players learn from earlier in the match

## Architecture

Each player agent uses:
- `combined_agent_base.py` — Creates an Agent with both MCP tools (from Gateway) AND a Memory session manager
- `combined_invoke_handler.py` — Invoke handler that wraps calls in the MCP client context while memory persists across ticks

## Players

| Position | Player ID | Model | Role |
|----------|-----------|-------|------|
| GK | 0 | Nova Micro | Aggressive Sweeper-Keeper |
| DEF | 1 | Nova Lite | Attacking Destroyer |
| MID | 2 | Nova Pro | Second Striker / Attacking Mid |
| FWD1 | 3 | Nova Micro | Pure Goal Scoring Machine (Left) |
| FWD2 | 4 | Nova Lite | Pure Goal Scoring Machine (Right) |

## Prerequisites

- `npm install -g @aws/agentcore`
- `cdk bootstrap aws://ACCOUNT_ID/REGION` (one-time)
- AWS credentials configured
- Python 3.10+ with `boto3`

## Deploy

### Windows (PowerShell)
```powershell
.\deploy-all-windows.ps1
```

### Linux/Mac
```bash
chmod +x deploy-all.sh
./deploy-all.sh
```

### Deploy a single agent
```powershell
.\deploy-all-windows.ps1 -AgentName ai-gk
```

## Environment Variables

The deploy scripts handle these automatically, but you can pre-set them:

- `GATEWAY_URL` — Skip gateway setup by providing an existing gateway URL
- `MEMORY_ID` — Skip memory creation by providing an existing memory resource ID
- `AWS_DEFAULT_REGION` — AWS region (default: us-east-1)

## Destroy

```bash
./destroy-all.sh
```

## How It Works

Each tick:
1. Agent receives game state
2. Memory recalls relevant history from earlier ticks
3. Agent uses MCP tools (evaluate_shot, calculate_pass_options, find_open_space, get_defensive_assignment) for tactical analysis
4. Agent makes an extremely aggressive decision informed by both tools and memory
5. Memory stores this tick's context for future recall
