# Stash + Strands travel agent

A small travel agent that uses Stash with Amazon Bedrock AgentCore Memory and a dummy MCP server, to show how Stash stores memory and tool results.

Open **[GUIDE.html](GUIDE.html)** for the full tutorial: concepts first, then a hands-on walkthrough.

| File | What it is |
|---|---|
| `agent.py` | The Strands agent with `StrandsStash` |
| `stash.toml` | Stash config: AgentCore Memory + the MCP server |
| `dummy_mcp/travel_server.py` | Fake flight and hotel API (MCP over HTTP, port 8766) |
| `inspect_memory.py` | Shows what Stash queued, what AWS stored, and what's in the mount |
| `build_guide.py` | Rebuilds `GUIDE.html` from the files above |

Before running, put your own AWS account ID and memory ID in `stash.toml` and `inspect_memory.py` (replace `YOUR_ACCOUNT_ID` and `YOUR_MEMORY_ID`).
