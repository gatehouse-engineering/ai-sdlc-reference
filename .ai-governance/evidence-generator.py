#!/usr/bin/env python3
"""Emit a SOC 2 / ISO 27001-oriented Markdown evidence bundle for one PR.

Binds the approved spec (SHA-256 + GitHub approval provenance), the diff, the
pre-write-guard result and the pytest JUnit results to a commit SHA. Works the
same whether the spec came from AWS AI-DLC or GitHub Spec Kit. Standard library
only. Control mappings are illustrative: confirm them with your auditor.
"""
import argparse, datetime, hashlib, json, os, re, subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

FRAMEWORKS = {"spec-kit": "GitHub Spec Kit", "aidlc": "AWS AI-DLC"}
CONTROLS = [  # (control objective, SOC 2 TSC, ISO/IEC 27001:2022 Annex A, evidence key)
    ("Change traces to an approved, hashed spec", "CC8.1", "A.8.32", "spec"),
    ("AI agent confined to declared scope; governance files protected", "CC6.1, CC8.1", "A.8.4, A.5.3", "guard"),
    ("Change tested before merge", "CC8.1", "A.8.29", "tests"),
    ("Independent human approval before merge", "CC8.1", "A.5.3, A.8.32", "review"),
]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def read(path):
    return Path(path).read_text() if path and Path(path).is_file() else ""


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    pairs = re.findall(r"^(\w+):[ \t]*(\S.*)$", m.group(1), re.M) if m else []
    return {k: v.strip().strip('"') for k, v in pairs}


def test_rows(junit_text):
    rows = []
    for case in ET.fromstring(junit_text).iter("testcase") if junit_text else []:
        bad = case.find("failure") is not None or case.find("error") is not None
        status = "FAIL" if bad else "SKIP" if case.find("skipped") is not None else "PASS"
        rows.append((f"{case.get('classname')}::{case.get('name')}", status, case.get("time", "0")))
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="origin/main")
    p.add_argument("--spec", default="")
    p.add_argument("--approval-json", default="", help="spec approval provenance written by CI")
    p.add_argument("--guard-log", default="")
    p.add_argument("--guard-outcome", default="", help="CI step outcome; overrides log parsing")
    p.add_argument("--junit", default="")
    p.add_argument("--docs-only", action="store_true", help="PR changes only Markdown: spec linkage is N/A")
    p.add_argument("--out", default="reports/evidence-bundle.md")
    a = p.parse_args()

    env = os.environ.get
    repo = env("GITHUB_REPOSITORY", "local")
    spec_text, meta = read(a.spec), front_matter(read(a.spec))
    approval = json.loads(read(a.approval_json) or "{}")
    guard = read(a.guard_log).strip() or "not run"
    guard_ok = a.guard_outcome == "success" if a.guard_outcome else guard.endswith("within policy")
    rows = test_rows(read(a.junit))
    tests_ok = bool(rows) and all(s != "FAIL" for _, s, _ in rows)
    spec_ok = None if a.docs_only else bool(spec_text) and meta.get("status") == "approved"
    status = {"spec": spec_ok, "guard": guard_ok, "tests": tests_ok}  # None = not applicable
    mark = lambda ok: "N/A (docs-only PR)" if ok is None else "PASS" if ok else "FAIL"
    passed = all(v for v in status.values() if v is not None)
    numstat = [l.split("\t") for l in git("diff", "--numstat", f"{a.base}...HEAD").splitlines() if l]
    via = (f"PR #{approval['pr']}, approved by {approval.get('approvers') or 'nobody recorded'}"
           if approval.get("pr") else "not available (local run, or spec merged without a PR)")

    out = [
        "# AI-SDLC Evidence Bundle", "",
        "| Field | Value |", "|---|---|",
        f"| Repository | `{repo}` |",
        f"| Pull request | #{env('PR_NUMBER', 'n/a')} |",
        f"| Framework | {FRAMEWORKS.get(meta.get('framework', ''), meta.get('framework', 'unspecified'))} |",
        f"| Head commit | `{git('rev-parse', 'HEAD')}` |",
        f"| Base | `{a.base}` @ `{git('rev-parse', a.base)}` |",
        f"| Workflow run | {env('GITHUB_SERVER_URL', '')}/{repo}/actions/runs/{env('GITHUB_RUN_ID', 'n/a')} |",
        f"| Generated (UTC) | {datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')} |", "",
        f"## 1. Spec linkage: {mark(spec_ok)}", "",
        f"- Spec: `{a.spec or 'none (docs/spec-only PR)'}`",
        f"- SHA-256: `{hashlib.sha256(spec_text.encode()).hexdigest() if spec_text else 'n/a'}`",
        *(f"- {k}: `{meta[k]}`" for k in ("spec_id", "status", "risk_tier", "approved_by", "approved_at") if k in meta),
        f"- Approval provenance (GitHub): {via}", "",
        "## 2. Change set", "", "| File | + | - |", "|---|---:|---:|",
        *(f"| `{f}` | {add} | {rm} |" for add, rm, f in numstat), "",
        f"## 3. Scope guard: {mark(guard_ok)}", "", "```text", guard, "```", "",
        f"## 4. Tests: {mark(tests_ok)}", "", "| Test | Result | Time (s) |", "|---|---|---:|",
        *(f"| `{n}` | {s} | {t} |" for n, s, t in rows), "",
        "## 5. Control mapping", "", "| Control objective | SOC 2 | ISO 27001:2022 | Status |", "|---|---|---|---|",
        *(f"| {c} | {soc} | {iso} | {mark(status[k]) if k in status else 'PENDING: enforced by branch protection'} |"
          for c, soc, iso, k in CONTROLS), "",
        "## 6. Gate decision", "",
        "**ELIGIBLE FOR HUMAN REVIEW**: merge still requires an approving review from CODEOWNERS."
        if passed else
        "**BLOCKED**: this PR cannot merge until every FAIL above is resolved and the gate re-runs.", "",
    ]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(out))
    print(f"evidence bundle written to {a.out}")


if __name__ == "__main__":
    main()
