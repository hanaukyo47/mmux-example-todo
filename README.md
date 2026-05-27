# mmux example todo

A tiny repository for trying mmux without risking a real project.

The default demo is deterministic and uses local fake `codex` / `claude`
commands from `fake-agents/`. It spends zero model tokens but still exercises
the mmux control loop:

- frontier discovers a task from the source comment marker
- the driver writes an isolated diff
- the peer reviewer requests changes once
- the driver fixes the diff
- reviewer approves
- tester gates and applies the patch to the main worktree

## Five-minute sandbox

```bash
git clone https://github.com/hanaukyo47/mmux-example-todo.git
cd mmux-example-todo
./demo.sh
```

The script expects `mmux`, `tmux`, `git`, and Python to be installed. Install
mmux first:

```bash
curl -fsSL https://raw.githubusercontent.com/hanaukyo47/mmux/main/install.sh | sh
```

If `~/.local/bin` is not on your `PATH`, run mmux as `~/.local/bin/mmux` or add:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

## Real agent run

After the deterministic sandbox, reset the repository and run with real Codex
and Claude Code CLIs:

```bash
git reset --hard HEAD
rm -rf .mmux
mmux doctor
mmux run . --minutes 10 --execute-agents
```

Real agent runs require authenticated `codex` and `claude` commands.
