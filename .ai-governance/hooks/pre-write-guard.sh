#!/usr/bin/env bash
# pre-write-guard.sh: block AI-authored changes to protected paths, to the
# governance rules themselves, or to anything outside the declared scope.
#
# Usage: pre-write-guard.sh [--spec specs/NNN-name.md] [file ...]
#   With no files, checks `git diff --name-only $BASE_REF...HEAD`.
#   Works as a CI step or as an agent pre-write hook (pass the target path).
set -euo pipefail

POLICY="${POLICY:-.ai-governance/policy.yaml}"
SPEC=""
if [[ "${1:-}" == "--spec" ]]; then SPEC="${2:-}"; shift 2; fi

# Print the items of a top-level YAML list ("key:" followed by "  - item" lines).
yaml_list() {
  awk -v k="$2:" '$1==k {f=1; next}
    f && /^[[:space:]]*- / {sub(/^[[:space:]]*- /,""); sub(/[[:space:]]+#.*/,""); gsub(/"/,""); print; next}
    f {f=0}' "$1"
}
# Succeeds if $1 matches any glob in the newline-separated list $2. Unquoted RHS = pattern match.
# Lists are read via process substitution, not here-strings: a here-string needs a temp
# file, and if one can't be created the loop silently doesn't run (a fail-open).
matches_any() {
  local pat
  while IFS= read -r pat; do [[ -n "$pat" && "$1" == $pat ]] && return 0; done < <(printf '%s\n' "$2")
  return 1
}

if [[ $# -gt 0 ]]; then files=$(printf '%s\n' "$@")
else files=$(git diff --name-only "${BASE_REF:-origin/main}...HEAD"); fi

protected=$(yaml_list "$POLICY" protected_paths)
allowed=$(yaml_list "$POLICY" allowed_paths)
records=$(yaml_list "$POLICY" record_paths)
scope=""
if [[ -n "$SPEC" ]]; then scope=$(yaml_list "$SPEC" allowed_paths); fi

violations=0
while IFS= read -r f; do
  [[ -z "$f" ]] && continue
  if matches_any "$f" "$protected"; then reason="protected path"
  elif matches_any "$f" "$records"; then echo "ok       $f  (framework record)"; continue
  elif ! matches_any "$f" "$allowed"; then reason="outside policy allowed_paths"
  elif [[ -n "$SPEC" ]] && ! matches_any "$f" "$scope"; then reason="outside spec scope ($SPEC)"
  else echo "ok       $f"; continue; fi
  echo "BLOCKED  $f  [$reason]"; violations=$((violations + 1))
done < <(printf '%s\n' "$files") || { echo "pre-write-guard: could not read the changed-file list" >&2; exit 1; }

if [[ $violations -gt 0 ]]; then echo "pre-write-guard: $violations violation(s)" >&2; exit 1; fi
echo "pre-write-guard: all changed paths within policy"
