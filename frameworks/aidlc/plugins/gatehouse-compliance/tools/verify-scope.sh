#!/usr/bin/env bash
# verify-scope.sh: AI-DLC gate sensor worker for gatehouse-compliance.
#
# Sensor contract: invoked as `<command> --stage <slug> --output-path <deliverable>`,
# prints ONE JSON line {"pass", "findings", "findings_count"} and always exits 0
# (a non-zero exit is recorded as "could not run", which also blocks the gate).
# Can also be run by hand: verify-scope.sh --output-path <any file in the intent>.
set -uo pipefail
set -f  # no glob expansion when splitting file lists

out=""
while [[ $# -gt 0 ]]; do
  case "$1" in --output-path|--file-path) out="${2:-}"; shift 2 ;; *) shift ;; esac
done

json() {  # json <pass> <findings...>
  local pass="$1"; shift
  local items="" f
  for f in "$@"; do f=${f//\\/\\\\}; f=${f//\"/\\\"}; items+="${items:+,}\"$f\""; done
  printf '{"pass":%s,"findings":[%s],"findings_count":%d}\n' "$pass" "$items" "$#"
  exit 0
}

root=$(git rev-parse --show-toplevel 2>/dev/null) || json false "not inside a git repository"
cd "$root"
guard=".ai-governance/hooks/pre-write-guard.sh"
[[ -f "$guard" ]] || json false "shared guard not found at $guard"

# Locate the intent's approved requirements (the AI-DLC spec carrying allowed_paths).
# GATEHOUSE_SPEC overrides the lookup (handy for local demos and tests).
intent=""
[[ "$out" =~ ^(.*/intents/[^/]+)/ ]] && intent="${BASH_REMATCH[1]}"
spec="${GATEHOUSE_SPEC:-}"
if [[ -z "$spec" && -n "$intent" ]]; then
  spec=$(find "$intent" -name requirements.md -path '*requirements-analysis*' | head -n1)
fi
[[ -n "$spec" ]] || json false "approved requirements.md not found for intent '${intent:-unknown}'"
grep -qE '^status:[[:space:]]*approved' "$spec" || json false "$spec is not status: approved"

# Everything that differs from base: committed, staged, unstaged and untracked.
changed=$( { git diff --name-only "${BASE_REF:-origin/main}" 2>/dev/null; git ls-files --others --exclude-standard; } | sort -u)
[[ -n "$changed" ]] || json true

result=$(bash "$guard" --spec "$spec" $changed 2>&1) && json true
findings=()
while IFS= read -r line; do findings+=("$line"); done < <(printf '%s\n' "$result" | grep '^BLOCKED')
[[ ${#findings[@]} -gt 0 ]] || findings=("guard failed: ${result##*$'\n'}")
json false "${findings[@]}"
