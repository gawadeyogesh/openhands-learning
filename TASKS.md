# Practice tasks for the agent

Paste one task at a time into Agent Canvas. After each one, check the changes with `git diff` and run the tests.

## Level 1: Easy
- [ ] "Explain what this project does and how its files are organized."
- [ ] "Add a `subtract(a, b)` function to app/calculator.py with a test."
- [ ] "Run the tests and tell me the result."

## Level 2: Medium
- [ ] "Add `multiply` and `divide`. `divide` should raise ValueError when dividing by zero. Add tests."
- [ ] "Add type hints and docstrings to every function."
- [ ] "Create a command-line interface so `python -m app 2 + 3` prints 5."

## Level 3: Harder
- [ ] "Add a `history` feature that remembers the last 10 calculations, with tests."
- [ ] "Add a GitHub Actions workflow that runs pytest on every push."
- [ ] "Find any bugs in this project, fix them and explain each fix."

## Tips for writing good prompts
- Be specific about what you want and where it should go.
- Ask the agent to **run the tests** before it finishes.
- Ask it to **explain** what it changed, so you learn from it.
