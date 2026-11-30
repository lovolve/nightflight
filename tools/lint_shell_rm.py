#!/usr/bin/env python3
"""지우는 명령의 대상이 **변수 바로 뒤의 `/`** 인 곳이 있나 — 빈 값이면 **루트**가 된다."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import root as _repo_root

LOOK = ("bin/*.sh", "bin/ledger.d/*.sh", "tools/*.sh", "tests/*.sh", "probe/*.sh", "hooks/*.sh")
면제 = "삭제검사: 글자다"

RM = re.compile(
    r'(?:^|[;&|{(]|\bthen\b|\bdo\b|\belse\b)\s*'
    r'(?:sudo\s+)?rm\s+(?:-[A-Za-z]*[rR][A-Za-z]*\s+)(?:-[A-Za-z-]+\s+)*'
)
VAR_SLASH = re.compile(r'"?\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?"?/')


def 본다(뿌리: Path):
    걸린것 = []
    for 꼴 in LOOK:
        for f in sorted(뿌리.glob(꼴)):
            if not f.is_file():
                continue
            try:
                글 = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for n, 줄 in enumerate(글.split("\n"), 1):
                if 줄.lstrip().startswith("#") or 면제 in 줄:
                    continue
                for m in RM.finditer(줄):
                    뒤 = 줄[m.end():]
                    v = VAR_SLASH.match(뒤)
                    if v:
                        걸린것.append((f.relative_to(뿌리), n, v.group(1), 줄.strip()[:88]))
                        break
    return 걸린것


if __name__ == "__main__":
    뿌리 = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else _repo_root()
    걸린것 = 본다(뿌리)
    if not 걸린것:
        sys.exit(0)
    print("  ⛔ 지울 곳을 적는 자리가 비면 맨 위 폴더부터 지우게 되는 곳이 %d 곳입니다." % len(걸린것))
    print("     2026-11-30 에 실제로 그랬습니다 — 그 자리가 비어서 앱 여섯 개가 사라졌습니다.")
    print("     고침: 폴더 «안»만 비울 때는 nf_rm_inside · 임시 폴더를 받을 때는 nf_tmpdir 를 쓰십시오.")
    for p, n, 이름, 글 in 걸린것:
        print("     · %s:%d  (%s 가 비면 맨 위 폴더)  %s" % (p, n, 이름, 글))
    sys.exit(1)
