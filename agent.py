"""Usage: python agent.py <session_id> "<question>" """
import sys
from stash_strands import StrandsStash
from strands import Agent
from strands.vended_tools import read, shell

session_id, question = sys.argv[1], sys.argv[2]

agent = Agent(
    system_prompt="You are a friendly travel assistant. Use what you know about the user.",
    tools=[read, shell],            # read files; shell runs ls/grep/cat in the Stash folder (runs ANY command — demo only)
    memory_manager=StrandsStash(    # ← the only Stash-specific line
        config_path="stash.toml",
        session_id=session_id,      # becomes the AgentCore session id
        mount_name="travel",        # the mount from `stash create travel`
    ),
    callback_handler=None,          # print the answer once
)

try:
    print(agent(question))
finally:
    agent.cleanup()