"""Build the concise Stash tutorial (GUIDE.html) from the travel_agent project files."""
import html
import re
from pathlib import Path

PROJ = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parent / "GUIDE.html"   
SCRATCH = Path("/private/tmp/claude-501/s/861805498802/scratchpad")

PLACEHOLDER_ID = "stash_travel-XXXXXXXXXX"
ACCOUNT = "123456789012"


def esc(s: str) -> str:
    return html.escape(s.rstrip("\n"), quote=False)


def anonymize(s: str) -> str:
    s = re.sub(r"stash_test-[A-Za-z0-9]+", PLACEHOLDER_ID, s)
    s = re.sub(r"arn:aws:bedrock-agentcore:us-west-2:\d{12}:", f"arn:aws:bedrock-agentcore:us-west-2:{ACCOUNT}:", s)
    return s


agent_py = esc((PROJ / "agent.py").read_text())
toml = esc(anonymize((PROJ / "stash.toml").read_text()))
inspect_py = esc(anonymize((PROJ / "inspect_memory.py").read_text()).replace(
    "# ← your memory ID from Setup 2", "# ← your memory ID from step 2"))
server_py = esc((PROJ / "dummy_mcp" / "travel_server.py").read_text())
reqs = esc((PROJ / "requirements.txt").read_text())
sysprompt = esc((SCRATCH / "injected_travel.txt").read_text())

CSS = """
  :root {
    --bg:#fafaf8; --card:#fff; --ink:#1f2328; --muted:#5f6670; --line:#e3e3df; --code:#f4f3ef;
    --accent:#c4501c; --soft:#fbeee7;
    --disk:#3e63dd; --disk-bg:#eef2ff; --folder:#0e8a9a; --folder-bg:#e6f6f7; --aws:#c26100; --aws-bg:#fff2e5;
    --agent:#7c5cc4; --agent-bg:#f2edfb; --mcp:#2f8f5b; --mcp-bg:#e8f6ee;
  }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#16171a; --card:#1e1f23; --ink:#ececec; --muted:#a3a7ae; --line:#33353b; --code:#26272c;
      --accent:#f08a5d; --soft:#3a281f; --disk:#8fa8ff; --disk-bg:#232a45; --folder:#5fd0dc; --folder-bg:#173236;
      --aws:#ffb066; --aws-bg:#3a2a18; --agent:#b9a2f0; --agent-bg:#2a2340; --mcp:#6fcf97; --mcp-bg:#1b3326; }
  }
  * { box-sizing:border-box; }
  html { scroll-behavior:smooth; }
  body { margin:0; background:var(--bg); color:var(--ink); font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Helvetica,Arial,sans-serif; }
  .layout { display:grid; grid-template-columns:240px 1fr; }
  nav { position:sticky; top:0; height:100vh; overflow:auto; padding:24px 14px; background:var(--card); border-right:1px solid var(--line); }
  nav b { display:block; font-size:15px; margin-bottom:10px; }
  nav .grp { font-size:11.5px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:var(--muted); margin:16px 8px 4px; }
  nav a { display:block; padding:4px 8px; border-radius:6px; color:var(--ink); text-decoration:none; font-size:14px; }
  nav a:hover { background:var(--code); }
  nav a.active { background:var(--soft); color:var(--accent); font-weight:600; }
  main { padding:36px 48px 120px; max-width:920px; }
  h1 { font-size:30px; margin:0 0 6px; line-height:1.2; }
  .lede { color:var(--muted); font-size:17px; margin:0 0 18px; }
  .part { font-size:13px; font-weight:800; letter-spacing:.1em; text-transform:uppercase; color:var(--accent); margin:40px 0 -6px; }
  h2 { font-size:22px; margin:0 0 6px; }
  h3 { font-size:14.5px; margin:18px 0 6px; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); }
  section { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:20px 24px; margin:18px 0; scroll-margin-top:16px; }
  .tag { display:inline-block; font-size:11.5px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:var(--accent); background:var(--soft); padding:2px 8px; border-radius:4px; margin-bottom:8px; }
  code { font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:.88em; background:var(--code); padding:1px 5px; border-radius:4px; }
  pre { font:13px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace; background:var(--code); border:1px solid var(--line); border-radius:8px; padding:12px 14px; overflow-x:auto; margin:8px 0; }
  pre code { background:none; padding:0; font-size:inherit; }
  .c { color:var(--muted); font-style:italic; }
  .out { border-left:3px solid var(--muted); }
  table { width:100%; border-collapse:collapse; font-size:14.5px; margin:8px 0; }
  th, td { text-align:left; padding:7px 9px; border-bottom:1px solid var(--line); vertical-align:top; }
  th { font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); }
  .where { display:inline-block; font-size:12px; font-weight:700; padding:2px 8px; border-radius:20px; white-space:nowrap; }
  .disk { color:var(--disk); background:var(--disk-bg); }
  .folder { color:var(--folder); background:var(--folder-bg); }
  .aws { color:var(--aws); background:var(--aws-bg); }
  .none { color:var(--muted); background:var(--code); }
  .places { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:12px 0 4px; }
  .place { border-radius:10px; padding:12px 14px; font-size:14px; }
  .place b { display:block; font-size:14.5px; margin-bottom:2px; }
  .place code { background:transparent; padding:0; }
  .note { background:var(--soft); border-radius:8px; padding:10px 14px; margin:12px 0; font-size:15px; }
  .note.ok { background:var(--folder-bg); }
  .say { border-left:3px solid var(--accent); padding:6px 12px; margin:10px 0; background:var(--code); border-radius:0 6px 6px 0; font-size:15px; }
  .say b:first-child { color:var(--accent); }
  details { margin:10px 0; } details summary { cursor:pointer; color:var(--accent); font-weight:600; }
  main a { color:var(--accent); text-decoration:none; } main a:hover { text-decoration:underline; }
  main a code { color:inherit; }
  figure.fig { margin:14px 0; } figure.fig img { width:100%; height:auto; border:1px solid var(--line); border-radius:8px; background:#fff; }
  figure.fig figcaption { font-size:13.5px; color:var(--muted); margin-top:6px; }
  ol.steps { margin:6px 0; padding-left:22px; } ol.steps li { margin:4px 0; }
  /* architecture diagram */
  .arch { display:grid; grid-template-columns:1fr 34px 1.25fr 34px 1fr; align-items:center; gap:0; margin:14px 0 6px; }
  .arch .col { display:flex; flex-direction:column; gap:10px; }
  .node { border:2px solid var(--line); border-radius:10px; padding:10px 12px; background:var(--card); font-size:13.5px; line-height:1.45; }
  .node b { display:block; font-size:14.5px; }
  .node small { color:var(--muted); }
  .n-agent { border-color:var(--agent); background:var(--agent-bg); }
  .n-stash { border-color:var(--disk); background:var(--disk-bg); }
  .n-folder { border-color:var(--folder); background:var(--folder-bg); }
  .n-aws { border-color:var(--aws); background:var(--aws-bg); }
  .n-mcp { border-color:var(--mcp); background:var(--mcp-bg); }
  .arch .arr { text-align:center; color:var(--muted); font-size:20px; }
  .flow { display:flex; flex-wrap:wrap; align-items:center; gap:6px; font-size:13.5px; margin:8px 0; }
  .flow span.box { border:1px solid var(--line); background:var(--code); border-radius:6px; padding:3px 8px; }
  .flow span.arr { color:var(--muted); }
  @media (max-width:860px) { .layout{grid-template-columns:1fr;} nav{position:static;height:auto;} main{padding:22px 16px;}
    .places{grid-template-columns:1fr;} .arch{grid-template-columns:1fr;} .arch .arr{transform:rotate(90deg);} }
"""

BODY = f"""
<main>
<h1>Stash + AgentCore Memory + MCP: a travel assistant that remembers</h1>
<p class="lede">You'll build a small travel agent. It <b>remembers</b> what you told it in earlier sessions (AgentCore Memory), and it <b>calls a travel API</b> (an MCP server) without flooding its context window. Stash sits in the middle and makes both work. Part 1 explains the ideas; Part 2 is the hands-on.</p>

<div class="part">Part 1 · Concepts</div>

<section id="why">
<span class="tag">Why</span>
<h2>The problem Stash solves</h2>
<p>An agent runs into two problems:</p>
<ul>
  <li><b>It forgets.</b> When a session ends, nothing carries over. The next session starts empty.</li>
  <li><b>Its context window fills up.</b> Every big tool result goes into the prompt in full, and is sent again on every step.</li>
</ul>
<p><b>Stash's idea:</b> put context in a <b>folder of files</b> instead of the prompt. The agent looks at that folder with tools it already knows (<code>ls</code>, <code>cat</code>, <code>grep</code>, <code>jq</code>) and reads only what it needs.</p>
<figure class="fig">
  <img src="images/stash-context-before-after.svg" alt="Without Stash, the tool result, document and memory records all go into the context window in full, and nothing carries over to the next session. With Stash, the window holds short previews that point to files in the mount, and the next session starts from those files.">
  <figcaption><b>Without Stash</b>, everything sits in the context window and is lost when the session ends. <b>With Stash</b>, the window holds short previews, the full content sits in files, and the next session starts from those files. (Image: <a href="https://github.com/strands-agents/stash/blob/main/docs/user/overview.md" target="_blank" rel="noopener">Stash docs</a>.)</figcaption>
</figure>
</section>

<section id="pieces">
<span class="tag">The pieces</span>
<h2>What we'll build</h2>
<div class="arch">
  <div class="col">
    <div class="node n-agent"><b>agent.py</b>A Strands agent<br><small>tools: read, shell<br>+ Stash's tools</small></div>
  </div>
  <div class="arr">⇄</div>
  <div class="col">
    <div class="node n-stash"><b>Stash daemon</b>Runs on your machine. Sends, fetches, saves, shortens.</div>
    <div class="node n-folder"><b>The mount folder</b><code>/tmp/stash-travel/</code><br><small>files the agent reads</small></div>
  </div>
  <div class="arr">⇄</div>
  <div class="col">
    <div class="node n-aws"><b>AgentCore Memory</b><small>AWS. Stores conversations, turns them into facts.</small></div>
    <div class="node n-mcp"><b>Travel MCP server</b><small>Fake flights and hotels, over HTTP.</small></div>
  </div>
</div>
<table>
<tr><th>Piece</th><th>Job</th></tr>
<tr><td><b>Agent</b> (Strands)</td><td>Talks to the model and calls tools. One line connects it to Stash: <code>memory_manager=StrandsStash(...)</code>.</td></tr>
<tr><td><b>Stash daemon</b></td><td>A background process that serves one or more <b>mounts</b>. A mount is a folder plus a list of <b>sources</b>.</td></tr>
<tr><td><b>Source 1: AgentCore Memory</b></td><td>Long-term memory. Stash <b>writes</b> each conversation to it and <b>reads</b> back the facts it extracts.</td></tr>
<tr><td><b>Source 2: an MCP server</b></td><td>A tool the agent can call. Stash calls it, saves the full result as a file, and gives the agent a short preview if the result is big.</td></tr>
</table>
</section>

<section id="flows">
<span class="tag">How it works</span>
<h2>Three flows</h2>

<h3>1. Write-back: every conversation is saved</h3>
<div class="flow">
  <span class="box"><code>agent(...)</code> ends</span><span class="arr">→</span>
  <span class="box"><span class="where disk">① queue on disk</span></span><span class="arr">→</span>
  <span class="box"><span class="where aws">② AgentCore event</span></span><span class="arr">→ ~1 min →</span>
  <span class="box"><span class="where aws">② facts</span> "The user is vegetarian."</span>
</div>
<p>Turned on by one line in <code>stash.toml</code>: <code>write.trajectory.actor = "demo-user"</code>. You write no code for it. AgentCore needs a <b>strategy</b> to turn conversations into facts.</p>

<h3>2. Read back: the next session finds the facts</h3>
<div class="flow">
  <span class="box"><span class="where aws">② facts</span></span><span class="arr">→ Stash downloads →</span>
  <span class="box"><span class="where folder">③ <code>…/facts/*.md</code></span></span><span class="arr">→ <code>ls</code>, <code>cat</code> →</span>
  <span class="box">agent</span>
</div>
<p>Stash downloads facts when the mount starts, and again whenever the agent calls <code>search</code>. Once a fact is a file, the agent can read it without asking AWS again.</p>

<h3>3. Tool calls: big results stay out of the prompt</h3>
<div class="flow">
  <span class="box">agent calls <code>travel_api__search_flights</code></span><span class="arr">→</span>
  <span class="box">Stash</span><span class="arr">→ HTTP →</span>
  <span class="box">MCP server</span><span class="arr">→</span>
  <span class="box">full result saved as a file</span><span class="arr">→</span>
  <span class="box">agent gets the result, or a <b>preview</b> if it's over 20,000 characters</span>
</div>
<p>The agent never connects to the MCP server itself. It calls Stash's copy of each tool, named <code>&lt;source&gt;__&lt;tool&gt;</code>.</p>
</section>

<section id="places">
<span class="tag">Remember these</span>
<h2>The 3 places data lives</h2>
<p>Each hands-on step says which of these it changes.</p>
<div class="places">
  <div class="place disk"><b>① Stash queue</b><code>~/.stash/mounts/travel/streams/</code><br>Conversations waiting to be sent to AWS (and a log of what was sent).</div>
  <div class="place aws"><b>② AgentCore Memory</b><b style="font-weight:400">AWS</b>Events = raw conversations.<br>Records = facts extracted from them.</div>
  <div class="place folder"><b>③ Mount folder</b><code>/tmp/stash-travel/</code><br>Files the agent reads: facts, tool schemas, tool results.</div>
</div>
</section>

<section id="prompt">
<span class="tag">Under the hood</span>
<h2>What the agent is told at start</h2>
<p>Inside <code>Agent(...)</code>, <code>StrandsStash</code> does three things:</p>
<ol class="steps">
  <li>Runs <code>stash hook --name travel --event session-start --source strands</code> and <b>appends its output to the system prompt</b>, as its own block after your prompt (about 4&nbsp;KB).</li>
  <li><b>Adds tools</b> from <code>stash mcp</code>: <code>search</code>, <code>status</code>, and one per MCP tool. Final list: <code>read, shell, search, status, travel_api__find_hotels, travel_api__search_flights</code>.</li>
  <li>Adds a hook that hands each finished turn to Stash (write-back).</li>
</ol>
<p>The appended text has two parts:</p>
<table>
<tr><th>Part</th><th>What it says</th></tr>
<tr><td><b>Fixed instructions</b></td><td>Context is in files at <code>/tmp/stash-travel</code>. Look with <code>ls</code>/<code>grep</code>/<code>cat</code> first. <code>search</code> when the files don't have it. Call source tools as <code>&lt;source&gt;__&lt;tool&gt;</code>. Check stored context before asking the user.</td></tr>
<tr><td><b>What the folder holds now</b></td><td>Generated fresh each time an agent starts: each source, how many files, which folders.</td></tr>
</table>
<details>
<summary>Show the exact text Stash appends (captured from this setup)</summary>
<pre><code>{sysprompt}</code></pre>
</details>
<p>The template files are in the Stash repo: <a href="https://github.com/strands-agents/stash/tree/main/crates/stash-prompts/templates/steering" target="_blank" rel="noopener"><code>templates/steering/</code></a> (fixed part) and <a href="https://github.com/strands-agents/stash/blob/main/crates/stash-prompts/templates/session_start/digest.md.j2" target="_blank" rel="noopener"><code>session_start/digest.md.j2</code></a> (what the folder holds).</p>
</section>

<section id="when">
<span class="tag">Fit</span>
<h2>When to use Stash</h2>
<table>
<tr><th>Use it when the agent…</th><th>Skip it when…</th></tr>
<tr><td>• gets tool results or documents too big to keep in every call<br>• works with several sources<br>• needs to remember across sessions<br>• comes back to earlier results in a long task</td>
<td>• tasks are short and results are small<br>• nothing needs to carry over<br><em>"For short tasks with small results, direct tools are the simpler path."</em></td></tr>
</table>
<div class="say"><b>Q: We already filter content at our MCP gateway. Why Stash?</b> They do different jobs. A gateway decides <i>which</i> tools an agent may call and <i>what</i> is allowed through (auth, policy, filtering, audit). Stash decides <i>how much</i> of an allowed result goes into the prompt, and <i>what is kept</i> for later sessions. They stack: agent → Stash → gateway → MCP servers. Stash even has AgentCore Gateway source types.</div>
</section>

<div class="part">Part 2 · Hands-on</div>

<section id="h0">
<span class="tag">Before you start</span>
<h2>What you need</h2>
<ul>
  <li>Python 3.11+, <code>jq</code>, and the <code>stash</code> CLI on your PATH (<code>stash --version</code> → <code>stash 0.1.0</code>)</li>
  <li>AWS credentials that can use Amazon Bedrock AgentCore, and the Bedrock model the agent uses</li>
  <li>Two terminals: one for the MCP server, one for everything else</li>
</ul>
<p>The finished project:</p>
<pre class="out"><code>travel_agent/
  requirements.txt
  stash.toml              <span class="c">← Stash config: 2 sources</span>
  agent.py                <span class="c">← the agent</span>
  inspect_memory.py       <span class="c">← shows the 3 places data lives</span>
  dummy_mcp/
    travel_server.py      <span class="c">← fake travel API (MCP over HTTP)</span></code></pre>
</section>

<section id="h1">
<span class="tag">Step 1</span>
<h2>Create the project</h2>
<pre><code>mkdir -p travel_agent/dummy_mcp &amp;&amp; cd travel_agent
python3 -m venv .venv &amp;&amp; source .venv/bin/activate
pip install -r requirements.txt</code></pre>
<p><code>requirements.txt</code>:</p>
<pre><code>{reqs}</code></pre>
<p>The <code>mcp</code> package (used by the server) comes in with these.</p>
</section>

<section id="h2">
<span class="tag">Step 2</span>
<h2>Create the AgentCore memory</h2>
<pre><code>aws bedrock-agentcore-control create-memory --region us-west-2 \\
  --name stash_travel --event-expiry-duration 30 \\
  --memory-strategies '[{{"semanticMemoryStrategy":{{
        "name":"user_facts",
        "namespaces":["/actor/{{actorId}}/facts/"]}}}}]'</code></pre>
<pre class="out"><code>"id":  "{PLACEHOLDER_ID}"            <span class="c">← you need this ID</span>
"arn": "arn:aws:bedrock-agentcore:us-west-2:{ACCOUNT}:memory/{PLACEHOLDER_ID}"
"status": "CREATING"                           <span class="c">→ ACTIVE about 2 minutes later</span></code></pre>
<p>The <b>semantic strategy</b> tells AWS to read each conversation and save short facts under <code>/actor/&lt;user&gt;/facts/</code>.</p>
<div class="note"><b>Two gotchas:</b> without a strategy, AWS stores conversations but never makes facts. And the path here must match <code>namespaces</code> in <code>stash.toml</code> (step 4), or the facts folder stays empty.</div>
<p><span class="where aws">② new, empty memory</span></p>
</section>

<section id="h3">
<span class="tag">Step 3</span>
<h2>Start the MCP server</h2>
<p>A fake travel API with two tools: <code>search_flights</code> (returns <b>300</b> flights, about 154&nbsp;KB, on purpose) and <code>find_hotels</code> (a small result). It serves MCP over <b>Streamable HTTP</b> and logs every call to <code>calls.log</code>.</p>
<details>
<summary>Show <code>dummy_mcp/travel_server.py</code> (full file)</summary>
<pre><code>{server_py}</code></pre>
</details>
<p>In <b>terminal 1</b>, leave it running:</p>
<pre><code>python dummy_mcp/travel_server.py</code></pre>
<pre class="out"><code>travel-api MCP server on http://127.0.0.1:8766/mcp
INFO:     Uvicorn running on http://127.0.0.1:8766 (Press CTRL+C to quit)</code></pre>
<p>Port 8766 is just a choice. If it's taken, change <code>PORT</code> here and the <code>url</code> in step 4.</p>
</section>

<section id="h4">
<span class="tag">Step 4</span>
<h2>Write <code>stash.toml</code> and create the mount</h2>
<pre><code>{toml}</code></pre>
<p>Put your memory's ARN in <code>arn</code>. The two blocks are the two sources. Only <code>prefs</code> has a <code>write</code> line, so only it gets the conversations.</p>
<p>In <b>terminal 2</b>:</p>
<pre><code>stash create travel --config stash.toml
stash status travel             <span class="c"># repeat until state: ready</span></code></pre>
<pre class="out"><code>Mount
  name: travel
  state: ready
  mount_point: /tmp/stash-travel
Sources
  prefs (agentcore-memory): started
  travel_api (mcp): started</code></pre>
<p>Stash connected to both sources and built the folder:</p>
<pre class="out"><code>/tmp/stash-travel/
  _sources/prefs.md                         <span class="c">← how to use the memory source</span>
  _sources/travel_api.md                    <span class="c">← the tools and their arguments</span>
  agentcore-memory/prefs/                   <span class="c">← facts will appear here</span>
  mcp/travel_api/_tools/search_flights.json <span class="c">← tool schemas</span>
  mcp/travel_api/_tools/find_hotels.json</code></pre>
<div class="note"><code>stash create</code> saves its own copy of the config in <code>~/.stash/mounts/travel/config.toml</code>. After editing <code>stash.toml</code>, apply it with <code>stash update --config stash.toml travel</code>.</div>
<p><span class="where folder">③ folder created</span> <span class="where disk">① mount state in <code>~/.stash/mounts/travel/</code></span></p>
</section>

<section id="h5">
<span class="tag">Step 5</span>
<h2>The agent: <code>agent.py</code></h2>
<pre><code>{agent_py}</code></pre>
<p><code>shell</code> lets the agent run <code>ls</code>, <code>cat</code> and <code>jq</code> on the folder, which is what Stash's instructions expect. It runs <b>any</b> command, so keep it to demos.</p>
</section>

<section id="h6">
<span class="tag">Step 6</span>
<h2>The inspector: <code>inspect_memory.py</code></h2>
<p>A helper for <b>looking</b>, not part of the agent. Run it after each agent run to see the 3 places. Put your memory ID in <code>MEMORY_ID</code>.</p>
<table>
<tr><th>Section</th><th>Shows</th></tr>
<tr><td><span class="where disk">1 queue</span></td><td>Every message of the session, and whether it was sent</td></tr>
<tr><td><span class="where aws">2 events</span></td><td>The conversation as stored in AWS (user and assistant messages)</td></tr>
<tr><td><span class="where aws">3 records</span></td><td>The facts AWS extracted, for this user, across all sessions</td></tr>
<tr><td><span class="where folder">4 folder</span></td><td>Every file in <code>/tmp/stash-travel</code></td></tr>
</table>
<details>
<summary>Show <code>inspect_memory.py</code> (full file)</summary>
<pre><code>{inspect_py}</code></pre>
</details>
</section>

<div class="part">Part 2 · Run it</div>

<section id="r1">
<span class="tag">Run 1</span>
<h2>Session 1: tell the agent about yourself</h2>
<p class="c">Outputs on this page are from our runs on 2026-12-05. The model's wording, and sometimes its exact steps, will differ for you.</p>
<pre><code>python agent.py trip-1 "Hi! I'm vegetarian and I always prefer a window seat."
python inspect_memory.py trip-1</code></pre>
<pre class="out"><code>Got it! I've noted your preferences:
- Vegetarian: I'll make sure to suggest vegetarian-friendly restaurants, meals, …
- Window seat: I'll always keep this in mind when it comes to flights, trains, …</code></pre>
<p>Inspector, trimmed:</p>
<pre class="out"><code>1) LOCAL QUEUE (Stash, local disk)
   entry 0: 5 messages, sent                    <span class="c">← question, tool call, tool result, two replies</span>
   waiting to go to AWS: 0 messages
2) AGENTCORE EVENTS (AWS, raw conversation)
   USER: Hi! I'm vegetarian and I always prefer a window seat.
   ASSISTANT: Got it! I've noted your preferences: …
3) AGENTCORE RECORDS (AWS, facts made by the semantic strategy)
   (none yet)                                   <span class="c">← AWS hasn't processed it yet</span></code></pre>
<p>When <code>agent(...)</code> finished, the turn went to the queue, then to AWS as an event. The program only waits for the local queue; if AWS is unreachable, Stash retries.</p>
<p><span class="where disk">① queue</span> <span class="where aws">② 1 event</span></p>
</section>

<section id="r2">
<span class="tag">Run 2</span>
<h2>Wait a minute: AWS makes facts</h2>
<pre><code>python inspect_memory.py trip-1</code></pre>
<pre class="out"><code>3) AGENTCORE RECORDS (AWS, facts made by the semantic strategy)
   - The user always prefers a window seat.
   - The user is vegetarian.</code></pre>
<p>No code ran. AgentCore's strategy read the event in the background.</p>
<p><span class="where aws">② 2 facts under <code>/actor/demo-user/facts/</code></span> <span class="where none">③ folder: not yet</span></p>
</section>

<section id="r3">
<span class="tag">Run 3</span>
<h2>Session 2: a new conversation, and it remembers</h2>
<pre><code>python agent.py trip-2 "I'm flying to Tokyo next week. Which seat and meal should I pick?"</code></pre>
<pre class="out"><code>Great news — I already know your preferences!
Seat: Window Seat. You always prefer a window seat …
Meal: Vegetarian Option. Since you're vegetarian, pre-select a vegetarian meal …</code></pre>
<p><code>trip-2</code> is a new session, so the conversation history is empty. The preferences can only come from memory:</p>
<ol class="steps">
  <li>The agent looks in <code>/tmp/stash-travel/agentcore-memory/prefs/</code>.</li>
  <li>If the facts aren't there yet, it calls <code>search</code>. Stash asks AWS and saves the hits as files.</li>
  <li>It reads them and answers. This turn is written back too, so AWS later adds: <em>"The user is flying to Tokyo next week."</em></li>
</ol>
<pre class="out"><code>/tmp/stash-travel/agentcore-memory/prefs/actor/demo-user/facts/
  2026-12-05__the-user-always-prefers-a-window-seat.md
  2026-12-05__the-user-is-vegetarian.md</code></pre>
<div class="say"><b>Point to make:</b> facts are stored per <b>user</b> (<code>demo-user</code>), not per session. A new <code>session_id</code> means a new conversation, but the same memory.</div>
<p><span class="where aws">② read</span> <span class="where folder">③ fact files</span> <span class="where disk">① queue</span> <span class="where aws">② event</span></p>
</section>

<section id="r4">
<span class="tag">Run 4</span>
<h2>Session 3: call a tool (small result)</h2>
<pre><code>python agent.py trip-3 "Find me a hotel in Tokyo"
cat dummy_mcp/calls.log</code></pre>
<p>In our run, the agent read the facts first, then called the hotel tool with <code>vegetarian_breakfast: true</code>, taken from memory:</p>
<pre class="out"><code>[TOOL] tool_use travel_api__find_hotels: {{"city": "Tokyo", "vegetarian_breakfast": true}}
[TOOL] tool_result travel_api__find_hotels: [ {{"name": "Tokyo Garden Inn", "price_usd": 180, …</code></pre>
<p>The server log shows the call arrived over HTTP. Stash saved the result in the folder, one folder per call:</p>
<pre class="out"><code>/tmp/stash-travel/mcp/travel_api/_tools_results/find_hotels/20261206T004411566Z-bd89117e/
  call_metadata.json          <span class="c">← input, time, is_error</span>
  content/structured.json     <span class="c">← the whole result</span></code></pre>
<p>The result is small (under 1&nbsp;KB), so the agent got all of it.</p>
<p><span class="where folder">③ saved result</span> <span class="where disk">① queue</span> <span class="where aws">② event, including the tool call</span></p>
</section>

<section id="r5">
<span class="tag">Run 5</span>
<h2>Session 4: a large result</h2>
<pre><code>python agent.py trip-4 "Find the cheapest nonstop economy flight from SFO to Tokyo on 2026-12-12 that has a window seat and a vegetarian meal"
python inspect_memory.py trip-4</code></pre>
<p><code>search_flights</code> returns 300 flights (154&nbsp;KB). That's over the limit, so the agent gets a <b>preview</b>:</p>
<pre class="out"><code>/tmp/stash-travel/mcp/travel_api/_tools_results/search_flights/20261206T010036235Z-87593f81/
  call_metadata.json  content/structured.json
[partial view, the whole answer is in the folder above:
  content/structured.json: 9% of 153.8 KiB; search it with jq]
[300]{{aircraft,airline,arrive,baggage,cabin,date,depart,…,window_seats_left}} same {{"date":"2026-12-12","from":"SFO","to":"TYO",…}}
["A330-300","Test Jet","21:15+1","2 checked","economy","10:50",1045,"PP100",1822,true,1,false,"YVR",0]
…
… and 171 more records of the answer</code></pre>
<p>Field names appear once, values shared by all records appear once, and the list stops after 129 flights with a pointer to the full file. What the agent did next:</p>
<table>
<tr><th>#</th><th>Step</th></tr>
<tr><td>1</td><td>Got the preview (about 15&nbsp;KB)</td></tr>
<tr><td>2</td><td>Ran <code>jq</code> on the full file:<br><code>[.[] | select(.cabin == "economy" and .stops == 0 and .veg_meal == true and .window_seats_left &gt; 0)] | sort_by(.price_usd) | .[0:5]</code></td></tr>
<tr><td>3</td><td>Answered: <b>PF227, $683</b>, nonstop, 2 window seats, vegetarian meal. Correct: checked against all 300.</td></tr>
</table>
<div class="say"><b>Point to make:</b> 6 of the 10 matching flights were <b>after</b> the cut-off. Answering from the preview alone would have been wrong. The file is what makes the answer reliable.</div>
<p>Stash's own numbers (<code>~/.stash/mounts/travel/metrics/metrics.jsonl</code>):</p>
<pre class="out"><code>stash.content.retrieved                  157,509 bytes   <span class="c">← from the server</span>
stash.content.surfaced                    15,136 bytes   <span class="c">← to the agent</span>
stash.content.estimated_tokens_deferred  ~35,600 tokens  <span class="c">← kept out of the prompt</span></code></pre>
<table>
<tr><th>Piece</th><th>Where it went</th></tr>
<tr><td>The full 157&nbsp;KB</td><td><span class="where folder">③ the file only</span>. Never in the prompt, never sent to AWS.</td></tr>
<tr><td>The preview and the <code>jq</code> output</td><td>The prompt, <span class="where disk">①</span>, and <span class="where aws">②</span> (write-back sends the conversation as the agent had it)</td></tr>
</table>
</section>

<div class="part">Wrap up</div>

<section id="inside">
<span class="tag">Look inside</span>
<h2>Stash's own folder: <code>~/.stash/mounts/travel/</code></h2>
<table>
<tr><th>Item</th><th>What it is</th></tr>
<tr><td><code>config.toml</code></td><td>The mount's copy of <code>stash.toml</code>. Changed only by <code>stash update</code>.</td></tr>
<tr><td><code>streams/&lt;session&gt;/log/</code></td><td><span class="where disk">① the queue</span>: each session's captured messages. Kept after sending.</td></tr>
<tr><td><code>streams/&lt;session&gt;/cursors/writer_prefs.json</code></td><td>How far the AWS writer got. <code>{{"next":1}}</code> = entry 0 is sent.</td></tr>
<tr><td><code>projection.json</code></td><td>An index of every file Stash put in the mount folder (kind, checksum, time).</td></tr>
<tr><td><code>metrics/</code></td><td>Counters: AWS calls, tool calls, bytes retrieved vs passed to the agent.</td></tr>
<tr><td><code>logs/search/</code></td><td>One line per <code>search</code> call.</td></tr>
</table>
<p>Two other useful commands: <code>stash tool call travel travel_api/search_flights --input '{{"origin":"SFO","destination":"TYO","date":"2026-12-12"}}'</code> shows the preview without the agent, and <code>stash redrive travel</code> resends turns that failed to send.</p>
</section>

<section id="prod">
<span class="tag">Before production</span>
<h2>Multiple users and sensitive data</h2>
<ul>
  <li><b>One mount = one identity.</b> Everyone using this mount is <code>demo-user</code> and shares one memory. <em>"One shared instance for many users isn't supported."</em> Run one Stash per user or session (for example, AgentCore Runtime), with the user ID filled in at runtime (<code>${{actorId}}</code> in the config, then <code>stash bind</code>).</li>
  <li><b>Write-back sends what the agent saw</b>, tool results included. Make a source writable only if it may hold that data, or pass <code>exclude_tool_blocks=True</code> to <code>StrandsStash</code>.</li>
  <li><b>Facts outlive the conversation.</b> Plan retention and deletion in AgentCore.</li>
  <li><b>Files in <code>/tmp</code> are readable by other users</b> on the machine. Use a private <code>mount_point</code> on shared servers.</li>
  <li><b>The startup instructions are text for the model</b>, not a security control. Use IAM for real boundaries.</li>
</ul>
</section>

<section id="cleanup">
<span class="tag">Clean up</span>
<h2>Remove everything and start again</h2>
<pre><code>lsof -ti tcp:8766 | xargs kill                 <span class="c"># 1. stop the MCP server (or Ctrl+C in terminal 1)</span>
rm dummy_mcp/calls.log
stash delete travel --yes --remove-data        <span class="c"># 2. the mount: folder, queue, saved config</span></code></pre>
<p>Step 2 refuses while turns are still unsent, so nothing is lost by accident. Then choose:</p>
<table>
<tr><th>AWS memory</th><th>Result</th></tr>
<tr><td><b>Keep it</b></td><td>Start again and the agent still knows you: the new mount downloads the facts.</td></tr>
<tr><td><b>Delete it</b> (permanent)</td><td><code>aws bedrock-agentcore-control delete-memory --region us-west-2 --memory-id {PLACEHOLDER_ID}</code><br>A clean start: repeat from step 2 and put the new ID in <code>stash.toml</code> and <code>inspect_memory.py</code>.</td></tr>
</table>
</section>

<section id="recap">
<span class="tag">Recap</span>
<h2>What to remember</h2>
<ol class="steps">
  <li><b>One line</b> in the agent (<code>memory_manager=StrandsStash(...)</code>) and a <b>config file</b> connect everything.</li>
  <li><b>Writing is automatic:</b> every turn goes queue → AgentCore. A strategy turns it into facts in about a minute.</li>
  <li><b>Reading is files:</b> facts and tool results land in <code>/tmp/stash-travel</code>, and the agent uses <code>ls</code>, <code>cat</code>, <code>jq</code>.</li>
  <li><b>Big tool results become previews;</b> the full result stays in a file, out of the prompt and out of AWS.</li>
  <li><b>Paths must match:</b> the strategy's namespace and <code>namespaces</code> in <code>stash.toml</code>.</li>
</ol>
</section>
</main>
"""

NAV = """
<nav>
  <b>Stash: hands-on</b>
  <div class="grp">Concepts</div>
  <a href="#why">Why Stash</a>
  <a href="#pieces">What we'll build</a>
  <a href="#flows">Three flows</a>
  <a href="#places">3 places data lives</a>
  <a href="#prompt">What the agent is told</a>
  <a href="#when">When to use it</a>
  <div class="grp">Hands-on</div>
  <a href="#h0">What you need</a>
  <a href="#h1">1. Project</a>
  <a href="#h2">2. AgentCore memory</a>
  <a href="#h3">3. MCP server</a>
  <a href="#h4">4. stash.toml &amp; mount</a>
  <a href="#h5">5. agent.py</a>
  <a href="#h6">6. inspect_memory.py</a>
  <div class="grp">Run it</div>
  <a href="#r1">Session 1: tell it</a>
  <a href="#r2">AWS makes facts</a>
  <a href="#r3">Session 2: it remembers</a>
  <a href="#r4">Session 3: a tool call</a>
  <a href="#r5">Session 4: a large result</a>
  <div class="grp">Wrap up</div>
  <a href="#inside">Stash's own folder</a>
  <a href="#prod">Before production</a>
  <a href="#cleanup">Clean up</a>
  <a href="#recap">Recap</a>
</nav>
"""

SCRIPT = """
<script>
  const links=[...document.querySelectorAll('nav a')];
  const io=new IntersectionObserver(es=>es.forEach(e=>{ if(e.isIntersecting){ links.forEach(l=>l.classList.toggle('active', l.getAttribute('href')==='#'+e.target.id)); } }),{rootMargin:'-15% 0px -75% 0px'});
  document.querySelectorAll('main section[id]').forEach(s=>io.observe(s));
</script>
"""

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stash + AgentCore Memory + MCP: hands-on</title>
<style>{CSS}</style>
</head>
<body>
<div class="layout">
{NAV}
{BODY}
</div>
{SCRIPT}
</body>
</html>
"""

OUT.write_text(page)
print("wrote", OUT, len(page), "bytes,", page.count("\n"), "lines")
