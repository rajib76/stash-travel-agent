"""Show the 3 places where data lands (AWS has two parts: events and records).

Usage: python inspect_memory.py <session_id>
"""
import json
import sys
from pathlib import Path

import boto3

MEMORY_ID = "YOUR_MEMORY_ID"   # ← your memory ID from Setup 2
ACTOR = "demo-user"
MOUNT = Path("/tmp/stash-travel")
QUEUE = Path.home() / ".stash/mounts/travel/streams"

if len(sys.argv) != 2:
    sys.exit("Usage: python inspect_memory.py <session_id>")
session_id = sys.argv[1]
aws = boto3.client("bedrock-agentcore", region_name="us-west-2")

print("1) LOCAL QUEUE (Stash, local disk)")
# The log is append-only; entries numbered below the writer's cursor are already in AWS.
session_dir = QUEUE / session_id
cursor = session_dir / "cursors/writer_prefs.json"
next_to_send = json.loads(cursor.read_text())["next"] if cursor.exists() else 0
pending = 0
for f in sorted(session_dir.glob("log/*.json")):
    turns = json.loads(f.read_text())["batch"]["turns"]
    sent = int(f.stem) < next_to_send
    pending += 0 if sent else len(turns)
    print(f"   entry {int(f.stem)}: {len(turns)} messages, {'sent' if sent else 'PENDING'}")
    for i, t in enumerate(turns):
        text = t["text"]
        if t["role"] == "TOOL":  # tool calls/results are JSON; show tool name + input/output
            j = json.loads(text)
            text = f"{j['type']} {j['name']}: {json.dumps(j.get('input', j.get('output')))}"
        print(f"     [{i}] {t['role']:<9} {' '.join(text.split())[:110]}")
print(f"   waiting to go to AWS: {pending} messages")

print("\n2) AGENTCORE EVENTS (AWS, raw conversation)")
events = aws.list_events(memoryId=MEMORY_ID, actorId=ACTOR, sessionId=session_id,
                         includePayloads=True)["events"]
for e in events:
    for p in e["payload"]:
        c = p.get("conversational")
        if c and c["role"] in ("USER", "ASSISTANT"):
            print(f"   {c['role']}: {c['content']['text'][:90]}")

print("\n3) AGENTCORE RECORDS (AWS, facts made by the semantic strategy)")
records = aws.list_memory_records(memoryId=MEMORY_ID,
                                  namespace=f"/actor/{ACTOR}/facts/")["memoryRecordSummaries"]
for r in records:
    print(f"   - {r['content']['text']}")
if not records:
    print("   (none yet)")

print("\n4) STASH FOLDER (files the agent can read)")
for f in sorted(MOUNT.rglob("*")):
    if f.is_file():
        print(f"   {f.relative_to(MOUNT)}")