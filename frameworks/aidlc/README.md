# AWS AI-DLC blueprint

Wires [AWS AI-DLC](https://github.com/awslabs/aidlc-workflows) into the shared gate in
[`.ai-governance/`](../../.ai-governance/) and [`ai-sdlc-gate.yml`](../../.github/workflows/ai-sdlc-gate.yml).
Tested on AI-DLC **2.12.0** (Dec 2026). AI-DLC moves fast, so pin your version and re-validate on upgrade.

This is an add-on and doesn't include AI-DLC. Install it from its own project first:
[repo](https://github.com/awslabs/aidlc-workflows) (MIT-0) ·
[docs](https://awslabs.github.io/aidlc-workflows/) ·
[Quick Start](https://github.com/awslabs/aidlc-workflows#quick-start) ·
[releases](https://github.com/awslabs/aidlc-workflows/releases/latest).
[Try it](#try-it) below works without it.

## Inner loop and outer loop

| | Inner loop (agent session) | Outer loop (CI) |
|---|---|---|
| What runs | `gatehouse-verify-scope`, a **blocking sensor** at the Code Generation gate | `ai-sdlc-gate` required checks on the PR |
| Can it be bypassed? | Yes: a human can record a logged override. AI-DLC calls its guard "a guardrail, not a security boundary" | No, once its checks are required and only break-glass maintainers can bypass (every bypass is logged) |
| Evidence | `aidlc-state.md` and `audit/` shards (approvals, sensor results) | `evidence-bundle.md` artifact |

Both loops run **the same guard with the same policy**. The sensor gives the agent early
feedback, and CI is the backstop. In the flow:

1. **Inception:** the agent writes `requirements.md` with the governance header (`status: approved`, `allowed_paths`). A human approves it at the gate, and it's merged in a docs-only PR.
2. **Code Generation:** at the gate, the sensor runs the guard. A protected or out-of-scope file keeps the gate closed (`SENSOR_FAILED`).
3. **PR:** the description cites `Spec: <path to requirements.md>`. CI re-checks everything, so an in-session override still gets caught (see the [blocked PR](../../examples/pr-blocked-example.md) and its [passing redo](../../examples/pr-passing-aidlc.md)).

## Try it

No AI-DLC install needed. From a clone of this repo:

```bash
SPEC=frameworks/aidlc/example-run/requirements.md

# 1. The shared guard, as the sensor calls it
.ai-governance/hooks/pre-write-guard.sh --spec $SPEC src/transfers/handler.py src/auth/session.py
# -> ok       src/transfers/handler.py
#    BLOCKED  src/auth/session.py  [protected path]

# 2. The sensor worker on your working tree (clean clone, then simulate the agent's edit)
GATEHOUSE_SPEC=$SPEC bash frameworks/aidlc/plugins/gatehouse-compliance/tools/verify-scope.sh
# -> {"pass":true,"findings":[],"findings_count":0}
mkdir -p src/auth && echo "def sign(r): return r" > src/auth/session.py
GATEHOUSE_SPEC=$SPEC bash frameworks/aidlc/plugins/gatehouse-compliance/tools/verify-scope.sh
# -> {"pass":false,"findings":["BLOCKED  src/auth/session.py  [protected path]"],"findings_count":1}
rm -rf src/auth
```

The sensor compares against `origin/main` (override with `BASE_REF`) and includes uncommitted and untracked files.

To watch the gate pass and block in a real AI-DLC run, follow the [end-to-end test](E2E-TEST.md).

## Install into a real project

1. **Copy the outer loop and build the plugin.**

   ```bash
   cp -R ai-sdlc-reference/.ai-governance ai-sdlc-reference/.github .
   aidlc plugin validate frameworks/aidlc/plugins/gatehouse-compliance
   aidlc plugin test frameworks/aidlc/plugins/gatehouse-compliance --install .
   aidlc plugin build claude --plugin-root frameworks/aidlc/plugins/gatehouse-compliance   # or kiro, codex, cursor ...
   cp -R ai-sdlc-reference/frameworks/aidlc/aidlc/spaces/default/knowledge/aidlc-shared aidlc/spaces/default/knowledge/
   ```

   `plugin validate` and `plugin test` don't run the sensor. Confirm it fires with
   `aidlc engine sensor fire gatehouse-verify-scope --stage code-generation --output-path <file>`.

2. **Required: add `## Guard Policy` and `## Change Scope` to your `org.md`.** Merge them from
   [`org.md`](aidlc/spaces/default/memory/org.md) into your `aidlc/spaces/default/memory/org.md`.
   Without them, `requirements.md` never gets `status: approved` and `allowed_paths`, and every
   Code Generation gate blocks with "not status: approved".

3. **Required: merge the AI-DLC install and the plugin to `main` before the first run.** The sensor
   counts every file that differs from `origin/main` as the agent's change, and a fresh install adds
   about 400 protected files under `.claude/` and `aidlc/spaces/*/memory/`. For local testing, commit
   them on a branch, `git tag aidlc-base`, and start the agent with `BASE_REF=aidlc-base`. Don't use
   `BASE_REF=HEAD`: it moves with each commit, so anything the agent commits would go unchecked.

## How it works

The blueprint has no scope logic of its own. It adapts the shared guard to AI-DLC's sensor contract:

```text
AI-DLC Code Generation gate
  └─ sensors/aidlc-gatehouse-verify-scope.md            fire_on: gate, blocking
      └─ tools/aidlc-sensor-gatehouse-verify-scope.ts    TS entry point AI-DLC runs, fails closed
          └─ tools/verify-scope.sh                       finds the intent's approved requirements.md
              └─ .ai-governance/hooks/pre-write-guard.sh   ← the same script CI's pre-write-guard job runs
                  ├─ .ai-governance/policy.yaml            protected_paths, allowed_paths, record_paths
                  └─ requirements.md front matter          status: approved, allowed_paths
```

| Path | Purpose |
|---|---|
| `plugins/gatehouse-compliance/.aidlc-plugin/plugin.json` | Plugin manifest: name, version, `core@>=2.12.0` dependency, marketplace key |
| `plugins/gatehouse-compliance/sensors/aidlc-gatehouse-verify-scope.md` | Sensor manifest: deterministic, `fire_on: gate`, `blocking` |
| `plugins/gatehouse-compliance/tools/aidlc-sensor-gatehouse-verify-scope.ts` | Sensor entry point: exports `main(argv)`, runs `verify-scope.sh`, reports `pass: false` if it can't |
| `plugins/gatehouse-compliance/tools/verify-scope.sh` | Sensor logic: runs the guard, prints `{pass, findings, findings_count}`. Also runnable by hand |
| `plugins/gatehouse-compliance/contributions/construction/code-generation.md` | Binds the sensor to the `code-generation` stage. Without it the sensor never fires |
| `aidlc/spaces/default/memory/org.md` | Org rules: `Guard Policy: Mode: strict` and the change-scope rules |
| `aidlc/spaces/default/knowledge/aidlc-shared/security-standards.md` | Team standards loaded by every agent |
| `example-run/` | A sample approved `requirements.md`, state file, and audit excerpt showing a sensor failure and logged override |
| `E2E-TEST.md` | Step-by-step real AI-DLC run |

The plugin is **strict-additive**: it never edits AI-DLC `core/`, so upgrades stay clean.

## Caveats

- **Bun is required.** AI-DLC 2.12.0 only runs sensors that are TypeScript files named `aidlc-sensor-<id>.ts` exporting `main(argv)`. A `bash` command fails the gate with `manifest command lacks a .ts script`. The `.ts` file wraps `verify-scope.sh`, which still needs `bash` and `git`.
- **Harness path.** The sensor `command` uses `.claude/tools/` for Claude Code. For Kiro use `.kiro/tools/`, and the matching folder for other harnesses.
- **Directory layout.** `plugins/` and `aidlc/spaces/` sit under `frameworks/aidlc/` here for readability. In a real project, `aidlc/` is at the repo root and the plugin lives in its own repo.
