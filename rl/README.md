# Using OpenHands as an RL environment

This folder turns the OpenHands agent into a small **reinforcement learning (RL) environment**:

```
reset  → fresh workspace with starter code
act    → the OpenHands agent edits files and runs commands
reward → hidden tests run; reward = fraction that pass (0.0 to 1.0)
log    → the full trajectory (every agent step) is saved as JSON
```

| RL word | What it is here |
|---|---|
| Environment | a temporary folder holding the task's `starter/` code |
| Policy | the agent, which is the LLM plus the terminal and file-editor tools |
| Action | one tool call, such as `pytest` or editing a file |
| Observation | the output of that tool call |
| Reward | `hidden_tests/` passed ÷ total; the agent never sees these tests |
| Episode | one attempt at one task |
| Trajectory | `rl/runs/<time>_<policy>/<task>_<n>.json` |

## 1. Sanity check (free, no API key needed)

```bash
uv run rl/run_episodes.py --policy noop     # does nothing          → mean_reward 0.0
uv run rl/run_episodes.py --policy oracle   # uses the real answer → mean_reward 1.0
```

If these two scores are not 0.0 and 1.0, the reward function is broken. Always check this first.

## 2. Run the real agent

```bash
export LLM_API_KEY="your-key"
export LLM_MODEL="anthropic/claude-sonnet-4-5-20250929"   # any LiteLLM model name
uv run rl/run_episodes.py --policy openhands --attempts 3
```

The output shows `mean_reward` and `pass@3`, the share of tasks solved in at least one of the 3 attempts.

Useful options: `--tasks 01_subtract`, `--max-steps 30`, `--temperature 0.7`.

## 3. Add your own task

```
rl/tasks/04_my_task/
  prompt.md               what the agent is asked to do
  starter/...             the code the agent starts with
  hidden_tests/test_*.py  how it is scored (kept secret until the end)
  oracle/...              a correct solution, used for the sanity check
```

## 4. From this to real RL training

This script **collects and scores experience**. That is the environment half of RL. Real training adds a learner:

1. **Best-of-N or rejection sampling:** keep only the trajectories with reward = 1.0 and fine-tune a model on them. This is the easiest place to start.
2. **Policy-gradient RL (for example PPO or GRPO):** feed the rewards to a trainer, such as an open-source RL library like veRL or SkyRL, which updates an open-weights model. This needs GPUs.
3. **Scale up:** use real GitHub bugs instead of toy tasks (for example SWE-Gym or SWE-bench-style tasks) and run episodes in Docker sandboxes in parallel.

Experiments to try:
- Compare `mean_reward` across two different models.
- Raise `--attempts` and watch `pass@k` go up.
- Lower `--max-steps` and watch the reward go down.
- Read a failed trajectory and work out where the agent went wrong.
