#!/bin/bash
LC_ALL=C; export LC_ALL
_nf_hp_dir="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd -P)"
nf_hook_project() {
  local d hit was=""
  for d in "$@"; do
    [ -n "$d" ] && [ -d "$d" ] && [ "$d" != "$was" ] || continue
    was="$d"
    hit="$(NIGHTFLIGHT_PROJECT_DIR="$d" bash -c '. "$1" >/dev/null 2>&1; nf_registered && printf "%s" "$NF_ROOT"' _ "$_nf_hp_dir/project-root.sh" 2>/dev/null)"
    [ -n "$hit" ] && { printf '%s' "$hit"; return 0; }
  done
  return 1
}
nf_hook_cwd() {
  python3 -I -c 'import json,sys
try: d=json.load(sys.stdin)
except Exception: d={}
print(str((d if isinstance(d,dict) else {}).get("cwd") or "").replace("\n",""))' 2>/dev/null
}
nf_hook_follow() {
  local c="${1:-}" hit
  [ -n "$c" ] && [ -n "${CLAUDE_PROJECT_DIR:-}" ] && [ "$c" != "$CLAUDE_PROJECT_DIR" ] && [ -z "${NIGHTFLIGHT_PROJECT_DIR:-}" ] || return 0
  hit="$(nf_hook_project "$CLAUDE_PROJECT_DIR" "$c")" || return 0
  CLAUDE_PROJECT_DIR="$hit"; export CLAUDE_PROJECT_DIR
}
