# OpenHands Learning 🙌

A beginner playground for learning **OpenHands Agent Canvas**, a browser UI where an AI coding agent reads, writes and runs code for you.

## 1. What is Agent Canvas, and why use it?

- You type a task in plain English, for example "add a subtract function and a test".
- The agent opens your project folder, edits files, runs commands and tests, and then shows you what it did.
- **Why use it:** you can learn faster by watching how an agent solves problems, automate boring work, and review its changes before you keep them.
- ⚠️ The agent runs with **your user's permissions** on your machine, so only open folders you are happy for it to change.

## 2. Install and run

You need Node.js 24 or later, npm, and `uv`. Check them with:

```bash
node --version
npm --version
uv --version
```

Install and start Agent Canvas:

```bash
npm install -g @openhands/agent-canvas
agent-canvas
```

Then open **http://localhost:8000** in your browser. If port 8000 is busy, run `agent-canvas --port 3000`.

No global install? Run `npx @openhands/agent-canvas` instead.

Docker option (open Docker Desktop first):

```bash
mkdir -p ~/projects
docker run -it --rm \
  -p 127.0.0.1:8000:8000 \
  -e AGENT_CANVAS_ALLOW_LAN_SESSION_KEY=true \
  -v openhands-data:/home/openhands/.openhands \
  -v ~/projects:/projects \
  ghcr.io/openhands/agent-canvas:latest
```

With Docker, the page is at http://localhost:8000/canvas. Clone this repo into `~/projects` so the agent can see it.

Press **Ctrl+C** to stop Agent Canvas.

## 3. First-time setup wizard

1. **Choose agent**: pick OpenHands, which is the default.
2. **Check backend**: confirm that the local server is running.
3. **Set up LLM**: choose a provider and model, then paste an API key. You can use an Anthropic, OpenAI or Google key, or an OpenHands Cloud key from app.all-hands.dev. You can change this later in **Settings → LLM**.
4. **Workflow template**: you can skip this for now.

## 4. Your first task

1. Clone this repo: `git clone https://github.com/gawadeyogesh/openhands-learning.git`
2. In Agent Canvas, click **Open Workspace** and select the `openhands-learning` folder.
3. Start a conversation and paste a task from [`TASKS.md`](TASKS.md).
4. Watch what the agent does, then review the changes with `git diff`.
5. Commit and push the changes you like.

## Next: use it as an RL environment

See [`rl/README.md`](rl/README.md). It runs the agent on tasks, scores each attempt with hidden tests, and saves trajectories.

## Project layout

```
app/calculator.py      tiny calculator, the code the agent works on
tests/test_calculator.py
TASKS.md               practice prompts, from easy to harder
```

Run the tests yourself: `uv run --with pytest pytest -q`

Docs: https://docs.openhands.dev/openhands/usage/agent-canvas/setup
