"""A tiny RL-style environment around the OpenHands agent.

One *episode* =
  1. reset   : copy a task's starter code into a fresh, empty workspace
  2. act     : a *policy* tries to solve the task in that workspace
  3. reward  : copy in hidden tests the policy never saw, run pytest,
               reward = fraction of hidden tests that pass (0.0 .. 1.0)
  4. log     : save the trajectory (every agent step) + reward as JSON

Policies:
  noop      does nothing             -> reward should be 0.0 (sanity check)
  oracle    copies the known answer  -> reward should be 1.0 (sanity check)
  openhands the real OpenHands agent -> the interesting one

Examples:
  uv run rl/run_episodes.py --policy oracle
  uv run rl/run_episodes.py --policy openhands --attempts 3
"""

# /// script
# requires-python = ">=3.12"
# dependencies = ["pytest", "openhands-sdk==1.73.1", "openhands-tools==1.73.1"]
# ///

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RL_DIR = Path(__file__).resolve().parent
TASKS_DIR = RL_DIR / "tasks"
RUNS_DIR = RL_DIR / "runs"


# ---------------------------------------------------------------- environment
def reset(task: Path) -> Path:
    """Fresh workspace with only the starter code (no hidden tests!)."""
    ws = Path(tempfile.mkdtemp(prefix=f"rl_{task.name}_"))
    shutil.copytree(task / "starter", ws, dirs_exist_ok=True)
    return ws


def reward(task: Path, ws: Path) -> tuple[float, str]:
    """Copy hidden tests in and score: passed / total."""
    tests = ws / "hidden_tests"
    shutil.rmtree(tests, ignore_errors=True)  # agent can't cheat by writing its own
    shutil.copytree(task / "hidden_tests", tests)
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "hidden_tests"],
        cwd=ws, capture_output=True, text=True, timeout=120,
    )
    out = proc.stdout + proc.stderr
    passed = sum(int(n) for n in re.findall(r"(\d+) passed", out))
    failed = sum(int(n) for n in re.findall(r"(\d+) (?:failed|error)", out))
    total = passed + failed
    return (passed / total if total else 0.0), out.strip().splitlines()[-1] if out.strip() else ""


# ---------------------------------------------------------------- policies
def policy_noop(task: Path, ws: Path, args) -> list:
    return []


def policy_oracle(task: Path, ws: Path, args) -> list:
    shutil.copytree(task / "oracle", ws, dirs_exist_ok=True)
    return [{"kind": "oracle", "note": "copied reference solution"}]


def policy_openhands(task: Path, ws: Path, args) -> list:
    os.environ.setdefault("OPENHANDS_SUPPRESS_BANNER", "1")
    from openhands.sdk import LLM, Agent, Conversation, Tool
    from openhands.tools.file_editor import FileEditorTool
    from openhands.tools.terminal import TerminalTool

    llm = LLM(
        model=os.getenv("LLM_MODEL", "anthropic/claude-sonnet-4-5-20250929"),
        api_key=os.getenv("LLM_API_KEY"),
        base_url=os.getenv("LLM_BASE_URL") or None,
        temperature=args.temperature,  # >0 => different attempts explore differently
    )
    agent = Agent(llm=llm, tools=[Tool(name=TerminalTool.name), Tool(name=FileEditorTool.name)])
    conv = Conversation(agent=agent, workspace=str(ws), max_iteration_per_run=args.max_steps)
    conv.send_message((task / "prompt.md").read_text()
                      + "\nWork only inside the current directory. Use the finish tool when done.")
    conv.run()

    traj = []
    for e in conv.state.events:
        try:
            traj.append(json.loads(e.model_dump_json()))
        except Exception:
            traj.append({"kind": type(e).__name__, "repr": repr(e)[:2000]})
    return traj


POLICIES = {"noop": policy_noop, "oracle": policy_oracle, "openhands": policy_openhands}


# ---------------------------------------------------------------- main loop
def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--policy", choices=POLICIES, default="oracle")
    p.add_argument("--tasks", nargs="*", help="task folder names (default: all)")
    p.add_argument("--attempts", type=int, default=1, help="episodes per task")
    p.add_argument("--max-steps", type=int, default=30, help="agent step budget")
    p.add_argument("--temperature", type=float, default=0.7)
    args = p.parse_args()
    if args.policy == "openhands" and not os.getenv("LLM_API_KEY"):
        sys.exit("Set LLM_API_KEY (and optionally LLM_MODEL) first. See rl/README.md")

    tasks = sorted(t for t in TASKS_DIR.iterdir() if t.is_dir())
    if args.tasks:
        tasks = [t for t in tasks if t.name in args.tasks]

    run_dir = RUNS_DIR / f"{time.strftime('%Y%m%d-%H%M%S')}_{args.policy}"
    run_dir.mkdir(parents=True)
    results = []

    for task in tasks:
        for k in range(args.attempts):
            ws = reset(task)
            t0 = time.time()
            try:
                traj = POLICIES[args.policy](task, ws, args)
                err = None
            except Exception as ex:  # a crashed episode just scores 0
                traj, err = [], f"{type(ex).__name__}: {ex}"
            r, summary = reward(task, ws)
            ep = {"task": task.name, "attempt": k, "policy": args.policy, "reward": r,
                  "tests": summary, "error": err, "seconds": round(time.time() - t0, 1),
                  "steps": len(traj), "trajectory": traj}
            (run_dir / f"{task.name}_{k}.json").write_text(json.dumps(ep, indent=2, default=str))
            results.append(ep)
            print(f"{task.name:18} attempt {k}  reward={r:.2f}  ({summary})")
            shutil.rmtree(ws, ignore_errors=True)

    # summary: mean reward and pass@k (task solved in at least one attempt)
    by_task: dict[str, list[float]] = {}
    for ep in results:
        by_task.setdefault(ep["task"], []).append(ep["reward"])
    mean = sum(ep["reward"] for ep in results) / len(results)
    pass_k = sum(max(v) == 1.0 for v in by_task.values()) / len(by_task)
    summary = {"policy": args.policy, "episodes": len(results), "mean_reward": round(mean, 3),
               f"pass@{args.attempts}": round(pass_k, 3)}
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print("\n" + json.dumps(summary, indent=2))
    print(f"trajectories saved in {run_dir.relative_to(RL_DIR.parent)}")


if __name__ == "__main__":
    main()
