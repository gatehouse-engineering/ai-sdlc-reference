#!/usr/bin/env bash
# check-policy.sh: deterministic Spec Kit check for the gatehouse-audit extension.
#
# Usage: check-policy.sh <feature-dir> [--diff]
#   <feature-dir> holds spec.md and tasks.md (e.g. specs/001-add-idempotency-key).
#   --diff  also checks files already changed vs base_ref (post-implementation).
# Delegates path decisions to the shared .ai-governance guard, so Spec Kit, AI-DLC
# and CI all enforce one policy.
set -euo pipefail

ext_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
config="$ext_dir/gatehouse-audit-config.yml"
cd "$(git rev-parse --show-toplevel)"

cfg() { awk -v k="$1:" '$1==k {sub(/^[^:]*:[[:space:]]*/, ""); gsub(/"/, ""); print; exit}' "$config" 2>/dev/null || true; }
guard="$(cfg guard_script)";   guard="${guard:-.ai-governance/hooks/pre-write-guard.sh}"
POLICY="$(cfg policy_file)";   export POLICY="${POLICY:-.ai-governance/policy.yaml}"
BASE_REF="$(cfg base_ref)";    export BASE_REF="${BASE_REF:-origin/main}"

feature="${1:?usage: check-policy.sh <feature-dir> [--diff]}"
spec="$feature/spec.md"
tasks="$feature/tasks.md"
fail() { echo "gatehouse-audit: FAIL - $*" >&2; exit 1; }

# 1. Spec is approved and declares its scope (constitution principles I and II).
[[ -f "$spec" ]] || fail "$spec not found"
grep -qE '^status:[[:space:]]*approved' "$spec"           || fail "$spec is not approved (front matter 'status: approved')"
grep -qE '^approved_by:[[:space:]]*[^[:space:]]' "$spec"  || fail "$spec has no approved_by"
grep -qE '^allowed_paths:' "$spec"                        || fail "$spec declares no allowed_paths"

# 2. Every file path named in tasks.md is in scope and not protected (principle III).
paths=()
if [[ -f "$tasks" ]]; then
  while IFS= read -r p; do paths+=("$p"); done < <(
    grep -oE '`[A-Za-z0-9._-]+/[A-Za-z0-9._/-]+\.[A-Za-z0-9]+`' "$tasks" | tr -d '`' | sort -u)
fi
echo "== planned paths in $tasks"
if [[ ${#paths[@]} -gt 0 ]]; then bash "$guard" --spec "$spec" "${paths[@]}"
else fail "no file paths found in $tasks (tasks must name exact paths)"; fi

# 3. Post-implementation: what actually changed.
if [[ "${2:-}" == "--diff" ]]; then
  echo "== changed paths vs $BASE_REF"
  bash "$guard" --spec "$spec"
fi

echo "gatehouse-audit: PASS - spec approved, plan and changes within policy"
