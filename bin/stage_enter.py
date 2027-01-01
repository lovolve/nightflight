#!/usr/bin/env python3
"""야간비행 도구"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

여기 = Path(__file__).resolve().parent
sys.path.insert(0, str(여기))
sys.path.insert(0, str(여기.parent / "tools"))
이름들 = ("0. 진단", "1. 기획", "2. 검증", "3. 설계", "4. 개발", "5. 테스트", "6. 출시", "7. 수정", "8. 출시후")


def main() -> int:
    try:
        입력 = json.loads(sys.stdin.read() or "{}")
        켠것 = str((입력.get("tool_input") or {}).get("skill") or "")
    except (ValueError, AttributeError):
        return 0
    m = re.fullmatch(r"(?:nightflight:)?([0-8])-[a-z-]+", 켠것)
    if not m:
        return 0
    번 = int(m.group(1))
    from registered import 제품폴더
    폴더 = 제품폴더(입력)
    if not 폴더:
        return 0
    환경 = dict(os.environ, NIGHTFLIGHT_PROJECT_DIR=폴더, CLAUDE_PROJECT_DIR=폴더)
    import stage_end
    기록 = next((p for p in (Path(폴더) / ".nightflight/ledger.tsv", Path(폴더) / ".claude/ledger.tsv") if p.is_file()), None)
    지금 = stage_end.지금(기록) if 기록 else None
    if 지금 is None or 번 <= 지금:
        return 0
    try:
        r = subprocess.run(["bash", str(여기 / "ledger.sh"), "단계", 이름들[번]], env=환경, cwd=폴더, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=40)
        끝, 글 = r.returncode, r.stdout.decode("utf-8", "replace").strip()
    except (OSError, subprocess.SubprocessError):
        return 0
    if 끝 == 0:
        머리 = f"야간비행: 단계 안내를 켜서 단계 기록을 «{이름들[지금]}»에서 «{이름들[번]}»로 옮겼습니다. 아래는 이 단계에 들어갈 때의 안내입니다."
    else:
        머리 = (f"야간비행: 단계 기록은 아직 «{이름들[지금]}»입니다. 끝나지 않은 것이 있어 «{이름들[번]}»로 옮기지 못했습니다.\n"
              f"사용자가 이 단계의 일을 시켰으면 지금 바로 옮기십시오: ledger.sh 단계 \"{이름들[번]}\" --이유 \"<사용자가 한 말>\" — 안 옮기면 조종석이 옛 단계로 남고 이 단계의 항목이 안 나옵니다.\n"
              "물어보시거나 미리 살펴보는 것이면 옮기지 마십시오.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": 머리 + "\n" + 글[:8000]}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
