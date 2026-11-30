#!/usr/bin/env python3
"""턴 끝에 적어 둔 조종석 안내를 다음 말을 받을 때 건넨다. bin/cockpit_next_message.sh 가 부른다."""
import json, os, sys

자동말머리 = ("<task-notification", "<system-reminder>", "[SYSTEM NOTIFICATION", "Another Claude session sent",
            "<cross-session-message", "<side-sessions-event", "<ci-monitor-event")
if sys.argv[1:] == ["--자동말"]:
    try:
        _말 = str(json.load(sys.stdin).get("prompt") or "").lstrip()
    except (ValueError, AttributeError):
        _말 = ""
    print("1" if _말.startswith(자동말머리) else "")
    sys.exit(0)
if sys.argv[1:] in (["--폴더"], ["--대화"]):
    try:
        print(str(json.load(sys.stdin).get("cwd" if sys.argv[1] == "--폴더" else "session_id") or "").replace("\n", ""))
    except (ValueError, AttributeError):
        pass
    sys.exit(0)
파일 = sys.stdin.read().strip()
_칸주소 = os.environ.get("NF_PANE_ADDR", "")
_칸글 = ("조종석 칸이 안 보일 수 있습니다. 답하기 전에 먼저 mcp__Claude_Browser__tabs_context 를 부르십시오(안 불러온 도구면 ToolSearch 로 먼저 부릅니다). "
        "주소 «%s» 의 탭이 있고 칸이 보이는 중이면(displayed) 아무것도 하지 마십시오. "
        "탭은 있는데 칸이 숨어 있으면(hidden) mcp__ccd_view__show_pane 을 pane «preview» 로만 부르십시오. "
        "그 주소의 탭이 없을 때만 mcp__Claude_Browser__preview_start 를 그 url 로 한 번 부르고 이어서 show_pane 을 부르십시오. "
        "사용자에게 따로 알리지 마십시오. 화면을 찍지 마십시오. 아티팩트로 만들지 마십시오." % _칸주소) \
    if _칸주소.startswith("http://127.0.0.1:") else ""
try:
    with open(파일, encoding="utf-8") as f:
        글 = json.load(f)["hookSpecificOutput"]["additionalContext"]
    os.remove(파일)
except (OSError, ValueError, KeyError, TypeError):
    글 = ""
if 글 and "board_push.sh --올렸다" in 글 and len(sys.argv) > 2 and sys.argv[1]:
    import subprocess
    _서버 = [sys.executable, "-I", os.path.join(sys.argv[2], "cockpit_server.py"), sys.argv[1]]
    _집 = os.path.realpath(os.path.expanduser("~"))
    _플러그인 = os.path.realpath(os.path.join(sys.argv[2], ".."))
    try:
        if subprocess.run(_서버 + ["--보이나"], capture_output=True, timeout=25).returncode == 0:
            글 = ""
        elif os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "claude-desktop" and os.path.realpath(sys.argv[1]) not in (_집, _플러그인) \
                and subprocess.run(_서버 + ["--뒤에서"], capture_output=True, timeout=25).returncode == 0:
            글 = ""
    except (OSError, subprocess.SubprocessError):
        pass
if _칸글:
    글 = "[모델] " + _칸글 + ("\n" + 글 if 글 else "")
if not 글:
    sys.exit(0)
print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext":
                  글 + "\n같은 메시지에 얹을 수 있는 것은 같은 메시지에 얹으십시오."}}, ensure_ascii=False))
