# AWS AI-DLC blueprint

How to wire [AWS AI-DLC](https://github.com/awslabs/aidlc-workflows) into the
shared, framework-agnostic gate in [`.ai-governance/`](../../.ai-governance/) and
[`ai-sdlc-gate.yml`](../../.github/workflows/ai-sdlc-gate.yml). Authored against
AI-DLC **2.12.0** (Dec 2026). AI-DLC moves fast, so pin your version and re-validate on upgrade.

## Before you start: install AI-DLC itself

This blueprint is an add-on and doesn't include AI-DLC. Install and learn the framework from its own project first:

- **Repo:** [awslabs/aidlc-workflows](https://github.com/awslabs/aidlc-workflows) (MIT-0)
- **Docs:** [awslabs.github.io/aidlc-workflows](https://awslabs.github.io/aidlc-workflows/)
- **Install:** [Quick Start](https://github.com/awslabs/aidlc-workflows#quick-start) · [install and lifecycle guide](https://github.com/awslabs/aidlc-workflows/blob/main/docs/guide/18-install-and-lifecycle.md) · [releases](https://github.com/awslabs/aidlc-workflows/releases/latest)

At the time of writing, setup is three steps: install the `aidlc` CLI, run `aidlc config --harness <claude|kiro|cursor|…>` and `aidlc doctor` in your project, then start a workflow with `/aidlc <your request>`. Upstream is the source of truth, so follow their Quick Start for current commands.

The [Try it](#try-it) section below doesn't need AI-DLC installed.

## Inner loop vs. outer loop

| | Inner loop (in the agent session) | Outer loop (in CI) |
|---|---|---|
| Where | AI-DLC engine: rules, sensors, approval gates | GitHub Actions, as a required status check |
| What enforces scope | `gatehouse-verify-scope` **blocking gate sensor** at Code Generation | `pre-write-guard.sh` on the PR diff |
| Can the agent bypass it? | A human can record a logged override. AI-DLC's own docs call its write guard "a guardrail, not a security boundary" | No, once its checks are required and only break-glass maintainers can bypass (and every bypass is logged) |
| Evidence | `aidlc-state.md` + `audit/` shards (approvals with Git Name, sensor results) | `evidence-bundle.md` artifact |

Both loops call **the same guard with the same policy**, so the check that passes in the session is the one that passes in CI.

## How it uses the shared `.ai-governance/` files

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

| Shared file | Used by, on the AI-DLC side | How |
|---|---|---|
| `.ai-governance/hooks/pre-write-guard.sh` | `tools/verify-scope.sh` | Called with the approved `requirements.md` and every changed file. `BLOCKED` lines become the sensor's `findings`. |
| `.ai-governance/policy.yaml` | The guard, plus `org.md` | The guard enforces it. `org.md` tells the agent up front not to touch `protected_paths`, so it doesn't try. |
| `.ai-governance/evidence-generator.py` | CI only | Runs once the PR cites `Spec: frameworks/aidlc/example-run/requirements.md`. Output: [passing](../../examples/pr-passing-aidlc.md) and [blocked](../../examples/pr-blocked-example.md). |
| `.github/workflows/ai-sdlc-gate.yml` | CI only | Runs the same guard on the PR diff, so a sensor override in the session doesn't get past CI. |

Example: the `SENSOR_FAILED` finding in [`example-run/audit.md`](example-run/audit.md) and section 3 of the [blocked PR bundle](../../examples/pr-blocked-example.md) both print the same guard line: `BLOCKED  src/auth/session.py  [protected path]`.

## What's here

| Path | AI-DLC concept | Purpose |
|---|---|---|
| `plugins/gatehouse-compliance/.aidlc-plugin/plugin.json` | Plugin manifest | Name, semver, `core@>=2.12.0` dependency, marketplace key, contributed subtrees |
| `plugins/gatehouse-compliance/sensors/aidlc-gatehouse-verify-scope.md` | Sensor manifest | Deterministic, `fire_on: gate`, `blocking`, `command: bun .claude/tools/aidlc-sensor-gatehouse-verify-scope.ts` |
| `plugins/gatehouse-compliance/tools/aidlc-sensor-gatehouse-verify-scope.ts` | Sensor worker (entry point) | Exports `main(argv)`, runs `verify-scope.sh` and passes its JSON through. Reports `pass: false` if the script can't run |
| `plugins/gatehouse-compliance/tools/verify-scope.sh` | Sensor logic | Runs the shared guard and prints `{pass, findings, findings_count}`. Also runnable by hand |
| `plugins/gatehouse-compliance/contributions/construction/code-generation.md` | Contribution (additive) | Binds the sensor to the `code-generation` stage and adds a prose step. Without it the sensor never fires |
| `aidlc/spaces/default/memory/org.md` | Org rules (space memory) | `Guard Policy: Mode: strict`, change-scope rules, inherited by every stage |
| `aidlc/spaces/default/knowledge/aidlc-shared/security-standards.md` | Tier 2 team knowledge | Cross-cutting standards loaded by every agent |
| `example-run/requirements.md` | Requirements Analysis output | The approved "spec", carrying the governance header (`status`, `allowed_paths`) |
| `example-run/aidlc-state.md` | Intent state file | Sample state, with Guard Policy strict and build-and-test awaiting approval |
| `E2E-TEST.md` | Walkthrough | Step-by-step real AI-DLC run that shows the gate passing, then blocking |
| `example-run/audit.md` | Audit shards (excerpt) | Gate approvals, the sensor **failing** on an `src/auth/` edit, and a developer's logged override, which CI then catches ([blocked PR](../../examples/pr-blocked-example.md)) |

The plugin is **strict-additive**. It never edits AI-DLC `core/`, only adds a sensor and a contribution, so upgrades stay clean.

## Flow

1. **Inception:** the agent produces `requirements.md`. Per `org.md`, it carries the governance header. A human approves it at the gate (`GATE_APPROVED`, with their Git Name), and it's merged in a docs-only PR.
2. **Construction, Code Generation:** the agent writes code. At the gate, `gatehouse-verify-scope` runs the shared guard. Any protected or out-of-scope path keeps the gate closed (`SENSOR_FAILED`).
3. **PR:** the description includes `Spec: <path to requirements.md>`. `ai-sdlc-gate` re-checks everything and emits the evidence bundle (see the [blocked PR](../../examples/pr-blocked-example.md) and its [passing redo](../../examples/pr-passing-aidlc.md)).

## Try it

No AI-DLC install needed. From a clone of this repo:

```bash
SPEC=frameworks/aidlc/example-run/requirements.md

# 1. The shared guard, as the sensor calls it
.ai-governance/hooks/pre-write-guard.sh --spec $SPEC src/transfers/handler.py src/auth/session.py
# -> ok       src/transfers/handler.py
#    BLOCKED  src/auth/session.py  [protected path]

# 2. The sensor worker itself, on your working tree (clean clone, then simulate the agent's edit)
GATEHOUSE_SPEC=$SPEC bash frameworks/aidlc/plugins/gatehouse-compliance/tools/verify-scope.sh
# -> {"pass":true,"findings":[],"findings_count":0}
mkdir -p src/auth && echo "def sign(r): return r" > src/auth/session.py
GATEHOUSE_SPEC=$SPEC bash frameworks/aidlc/plugins/gatehouse-compliance/tools/verify-scope.sh
# -> {"pass":false,"findings":["BLOCKED  src/auth/session.py  [protected path]"],"findings_count":1}
rm -rf src/auth
```

The sensor compares against `origin/main` (override with `BASE_REF`) and includes uncommitted and untracked files.

To run a full AI-DLC workflow with the plugin installed and watch the gate pass and block, follow the [end-to-end test](E2E-TEST.md).

## Install into a real project

1. **Copy the shared outer loop and build the plugin.**

   ```bash
   # In your project: copy the shared outer loop
   cp -R ai-sdlc-reference/.ai-governance ai-sdlc-reference/.github .

   # Validate and test the plugin against your install (AI-DLC CLI)
   aidlc plugin validate frameworks/aidlc/plugins/gatehouse-compliance
   aidlc plugin test frameworks/aidlc/plugins/gatehouse-compliance --install .
   aidlc plugin build claude --plugin-root frameworks/aidlc/plugins/gatehouse-compliance   # or kiro, codex, cursor ...

   # Space knowledge: merge into your space
   cp -R ai-sdlc-reference/frameworks/aidlc/aidlc/spaces/default/knowledge/aidlc-shared aidlc/spaces/default/knowledge/
   ```

   `plugin validate` and `plugin test` don't run the sensor itself. Confirm it fires with
   `aidlc engine sensor fire gatehouse-verify-scope --stage code-generation --output-path <file>`.

2. **Required: add the `## Guard Policy` and `## Change Scope` sections to your `org.md`.**
   Copy them from [`org.md`](aidlc/spaces/default/memory/org.md) into your own
   `aidlc/spaces/default/memory/org.md` (merge, don't overwrite). Without `## Change Scope`,
   the agent won't write `status: approved` and `allowed_paths` into `requirements.md`, and
   the sensor blocks every Code Generation gate with "not status: approved".

3. **Required: merge the AI-DLC install and the plugin to `main` before the first run.**
   The sensor treats every file that differs from `origin/main`, plus every untracked file,
   as the agent's change. A fresh AI-DLC install adds about 400 files under `.claude/` and
   `aidlc/spaces/*/memory/`, which are protected paths, so the first gate blocks before the
   agent has written anything. For local testing without merging, commit them on a branch,
   tag that commit (`git tag aidlc-base`) and start the agent with `BASE_REF=aidlc-base`.
   Don't use `BASE_REF=HEAD`: it moves with every commit, so anything the agent commits
   would no longer be checked.

## Caveats

- **Bun is required.** AI-DLC 2.12.0 only runs sensors that are TypeScript files named `aidlc-sensor-<id>.ts` exporting `main(argv)`, so the sensor `command` is `bun .claude/tools/aidlc-sensor-gatehouse-verify-scope.ts`. A `bash` command fails the gate with `manifest command lacks a .ts script`. The `.ts` file only wraps `verify-scope.sh`, which still needs `bash` and `git`.
- **Harness path.** Claude Code is the default: the sensor `command` uses `.claude/tools/`. For Kiro, change it to `.kiro/tools/`, and use the matching folder for other harnesses.
- **Directory layout.** `plugins/` and `aidlc/spaces/` sit under `frameworks/aidlc/` here for readability. In a real project, `aidlc/` is at the repo root and the plugin lives in its own repo.
