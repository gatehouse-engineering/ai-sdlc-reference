# End-to-end test: AI-DLC + the gatehouse-compliance plugin

Run one real AI-DLC workflow and watch the plugin **pass** a change that stays in
scope, then **block** one that doesn't. It takes about 30 minutes.

> **AI-DLC version: 2.12.0.** This blueprint is tested on 2.12.0 only. Install and
> pin exactly that version (step 2).

**You need:**

- macOS or Linux, with `git` and `bash`
- Python 3, for the project's tests
- [Bun](https://bun.sh), which runs the plugin's sensor. Check with `bun --version`,
  or install it with `curl -fsSL https://bun.sh/install | bash`
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code), signed in with a
  model your account can use

## 1. Clone the repo

```bash
git clone https://github.com/gatehouse-engineering/ai-sdlc-reference.git
cd ai-sdlc-reference
git checkout -b aidlc-e2e
```

Everything below happens on the `aidlc-e2e` branch, and step 10 deletes it.

## 2. Install AI-DLC 2.12.0 and pin it

```bash
curl -fsSL https://github.com/awslabs/aidlc-workflows/releases/download/v2.12.0/install.sh | sh -s -- --version 2.12.0
export PATH="$HOME/.local/bin:$PATH"
aidlc --version                    # must say: aidlc 2.12.0
```

Then pin this project to that version and set it up for Claude Code:

```bash
aidlc config --pin 2.12.0
aidlc config --harness claude --mcp none
aidlc doctor                       # expect: 0 problems
```

`--pin 2.12.0` writes `.aidlc-version`, so this project keeps using 2.12.0 even if
you update AI-DLC later.

## 3. Add the governance rules

`aidlc config` created `aidlc/spaces/default/memory/org.md` at the repo root. Open
it and add these two things, copied from this blueprint's
[`frameworks/aidlc/aidlc/spaces/default/memory/org.md`](aidlc/spaces/default/memory/org.md):

- Under `## Guard Policy`, the line `Mode: strict`
- The whole `## Change Scope` section

This makes AI-DLC ask you which files the AI may change, and record them as
`allowed_paths` in the approved `requirements.md`. The plugin enforces that list.
Without this step, every Code Generation gate blocks with `is not status: approved`.

## 4. Commit the setup

```bash
git add -A && git commit -m "AI-DLC 2.12.0 setup"
```

The plugin treats every file that differs from the base commit (step 6) as a change
made by the AI. Committing now keeps AI-DLC's own files out of the check.

## 5. Install the plugin

Build it, and print the folder you'll need in a moment:

```bash
aidlc plugin build claude ../gatehouse-dist --plugin-root frameworks/aidlc/plugins/gatehouse-compliance
(cd ../gatehouse-dist && pwd)      # copy the path it prints
```

Start Claude Code with `claude`, then run:

```text
/plugin marketplace add <the path you copied>
/plugin install gatehouse-compliance@gatehouse-aidlc-plugins
```

Choose **Install for you, in this repo only (local scope)**, then run
`/reload-plugins` and `/exit`.

Back in the terminal:

```bash
aidlc engine plugin sync
aidlc engine plugin list           # expect: gatehouse-compliance 0.1.1 ... current
git add -A && git commit -m "Install gatehouse-compliance"
```

## 6. Set up the tests and the base commit

The Build & Test stage runs `pytest`. Install it in a virtual environment, because
Homebrew and many Linux Pythons refuse a system-wide `pip install`. `.venv/` is
git-ignored, so the plugin doesn't see it.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

Then mark the commit the plugin should compare against, and start Claude Code:

```bash
git tag aidlc-e2e-base
BASE_REF=aidlc-e2e-base claude
```

Everything that differs from `aidlc-e2e-base` counts as the AI's change. Without
`BASE_REF`, the plugin compares against GitHub's `main`, which doesn't have your
setup commits, and blocks on them.

A tag stays put, so changes still count even if the AI or AI-DLC commits them
during the run. (`BASE_REF=HEAD` would move with each commit and hide them.) If
you restart Claude Code, run `source .venv/bin/activate` and
`BASE_REF=aidlc-e2e-base claude` again.

## 7. Run the workflow

In Claude Code, run:

```text
/aidlc --scope poc Reject transfers where source == destination in src/transfers/handler.py, with a test in src/tests/.
```

Approve each stage. When it asks **"Which paths may this change touch?"**, pick
**`src/transfers/**` and `src/tests/**`**.

When Claude Code asks permission to run a command, choose **Yes** rather than
"always allow". "Always allow" writes to `.claude/settings.local.json`, which is
a protected path, so the gate would block on it.

## 8. Watch it pass, then block

The check runs when Code Generation finishes and asks for approval, and again
after every **Request Changes**.

**Pass:** at the **Code Generation** gate, only the allowed files changed, so the
gate shows Approve. **Don't approve yet.**

**Block 1, a protected file (easiest):** `src/auth/` is always blocked. In Claude Code:

```text
!mkdir -p src/auth && echo x > src/auth/session.py
```

Choose **Request Changes** and say `retry the gate`. The gate stays closed:

```text
BLOCKED  src/auth/session.py  [protected path]
```

Undo it with `!rm -r src/auth`.

**Block 2, the AI drifts (realistic):** choose **Request Changes** and say
`Also add a line to README.md about the new rule.` The gate stays closed with a
line like:

```text
BLOCKED  README.md  [outside spec scope (aidlc/spaces/default/intents/<your-intent>/inception/requirements-analysis/requirements.md)]
```

If the AI refuses, run `!echo "- note" >> README.md` yourself and retry. Undo it
with `!git checkout README.md`.

**Finish:** with the extra files gone, retry the gate. It passes, so approve Code
Generation, then Build & Test.

Never choose **Override blocking sensors**. It opens the gate without the check.

## 9. See the evidence

In `aidlc/spaces/default/intents/<your-intent>/`:

- `inception/requirements-analysis/requirements.md`: the approved `allowed_paths`
- `audit/*.md`: search for `gatehouse` to see `SENSOR_PASSED` and `SENSOR_FAILED`
- `.aidlc-engine/sensors/code-generation/`: one report per block, listing the files

## 10. Clean up

In Claude Code, uninstall the plugin, then exit:

```text
/plugin uninstall gatehouse-compliance@gatehouse-aidlc-plugins
/exit
```

Back in the terminal, throw away the run and the test branch:

```bash
deactivate
git reset --hard && git clean -fd
git checkout main
git branch -D aidlc-e2e && git tag -d aidlc-e2e-base
rm -rf ../gatehouse-dist .venv
```

`git reset --hard` and `git clean -fd` remove the AI's uncommitted edits first, so
they don't follow you onto `main`.

## If something goes wrong

| You see | Fix |
|---|---|
| `manifest command lacks a .ts script` | Old plugin (0.1.0). Pull the latest `main`, rebuild and reinstall the plugin (step 5), and check `aidlc engine plugin list` shows 0.1.1 or later |
| `bun: command not found`, or the sensor "could not run" | Install Bun (see "You need"), then restart Claude Code |
| Hundreds of `BLOCKED .claude/...` or `aidlc/spaces/.../memory/...` files | The setup isn't committed, or `BASE_REF` isn't set. Commit (steps 4 and 5), then restart with `BASE_REF=aidlc-e2e-base claude` (step 6) |
| `BLOCKED .claude/settings.local.json` mid-run | You chose "always allow" in a permission prompt. Run `!git checkout .claude/settings.local.json`, then retry the gate |
| `is not status: approved` | `org.md` is missing the Change Scope section (step 3) |
| `pytest: command not found` in Build & Test | The virtual environment isn't active. Exit, `source .venv/bin/activate`, and restart Claude Code (step 6) |
| `aidlc --version` isn't 2.12.0 | Re-run step 2, then `aidlc config --pin 2.12.0` |
| `403 ... model is not available` | Run `/model` in Claude Code and pick a model your account has |
