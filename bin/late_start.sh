#!/bin/bash
LC_ALL=C; export LC_ALL
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/python_ok.sh" 2>/dev/null && { nf_python_ok || exit 0; }
IN="$(python3 -I "$HERE/hook_in.py" 2>/dev/null)" || exit 0
. "$HERE/hook_project.sh" 2>/dev/null || exit 0
_cwd="$(printf '%s' "$IN" | nf_hook_cwd)"
[ -n "$_cwd" ] && [ -n "${CLAUDE_PROJECT_DIR:-}" ] && [ "$_cwd" != "$CLAUDE_PROJECT_DIR" ] || exit 0
nf_hook_project "$CLAUDE_PROJECT_DIR" >/dev/null && exit 0
_root="$(nf_hook_project "$_cwd")" || exit 0
_sid="$(printf '%s' "$IN" | python3 -I -c 'import json,sys
try: print(str(json.load(sys.stdin).get("session_id") or "").replace("\n",""))
except Exception: pass' 2>/dev/null)"
[ -n "$_sid" ] || exit 0
_st="$(NIGHTFLIGHT_PROJECT_DIR="$_root" bash -c '. "$1" >/dev/null 2>&1; printf "%s" "$NF_STATE"' _ "$HERE/project-root.sh")"
grep -qxF "$_sid" "$_st/internal/start_given" 2>/dev/null && exit 0
printf '{"source":"startup","session_id":"%s"}' "$(printf '%s' "$_sid" | tr -cd 'A-Za-z0-9_-')" \
  | NIGHTFLIGHT_PROJECT_DIR="$_root" CLAUDE_PROJECT_DIR="$_root" bash "$HERE/session_start.sh" 2>/dev/null \
  | python3 -I -c 'import json,sys
try:
    d=json.load(sys.stdin); d["hookSpecificOutput"]["hookEventName"]="UserPromptSubmit"; print(json.dumps(d, ensure_ascii=False))
except Exception: pass' 2>/dev/null
exit 0
