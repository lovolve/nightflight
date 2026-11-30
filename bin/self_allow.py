#!/usr/bin/env python3
"""야간비행 자기 기록 명령은 묻지 않고 바로 실행되게 한다 — 클로드 코드 «명령 실행 전» 자동 점검(PreToolUse · Bash)."""
import json
import os
import shlex
import sys

뿌리 = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
믿는것 = {os.path.join(뿌리, x) for x in ("bin/ledger.sh", "bin/board_push.sh", "bin/brain.sh", "tools/app_preflight.sh")}
받는환경값 = ("NIGHTFLIGHT_PROJECT_DIR=",)
묻는명령 = {"기여동의", "기여", "기여취소", "조종석동의"}


def 허락하나(명령: str) -> bool:
    if not 명령 or any(c in 명령 for c in ("\n", "\r", "$", "`", ";", "&", "|", ">", "<", "\\")):
        return False
    try:
        낱 = shlex.split(명령, posix=True)
    except ValueError:
        return False
    while 낱 and 낱[0].startswith(받는환경값):
        낱 = 낱[1:]
    if not 낱:
        return False
    if 낱[0] in ("bash", "/bin/bash") and len(낱) > 1:
        낱 = 낱[1:]
    if "=" in 낱[0]:
        return False
    실행 = os.path.realpath(os.path.expanduser(낱[0]))
    if 실행 not in 믿는것:
        return False
    if 실행.endswith("/bin/ledger.sh") and len(낱) > 1 and 낱[1] in 묻는명령:
        return False
    return True


def main() -> int:
    try:
        d = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0
    if not isinstance(d, dict) or d.get("tool_name") != "Bash":
        return 0
    명령 = str((d.get("tool_input") or {}).get("command") or "").strip()
    if 허락하나(명령):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow",
                                                 "permissionDecisionReason": "야간비행 기록 명령"}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
