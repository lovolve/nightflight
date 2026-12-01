#!/usr/bin/env python3
"""화면 글에서 «이렇게 하십시오»라고 적어 준 이름이 실제로 있나 — 적힌 대로 했는데 아무 일도 안 나는 자리다."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import root as _repo_root

LOOK_PY = ("tools/*.py", "bin/*.py", "hooks/*.py")
LOOK_SH = ("bin/*.sh", "bin/ledger.d/*.sh", "tools/*.sh", "tests/*.sh", "probe/*.sh", "hooks/*.sh")
면제 = "이름검사:"
지시말 = ("쓰십시오", "쓰는 법", "고침", "고치기", "고치십시오", "돌리십시오", "적으십시오", "[모델]", "바꾸십시오")

SAY_SH = re.compile(r'^\s*(?:(?:else|then|elif|if|&&|\|\|)\s+)*(?:ok|fail|skip|echo|printf)\s')
QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"')
만든것 = re.compile(r'^\s*(?:function\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*\(\)')
파일이름 = re.compile(r'(?<![\w.-])([A-Za-z_가-힣][A-Za-z0-9_.가-힣-]*\.(?:py|sh))(?![\w-])')
셸이름 = re.compile(r'\b(nf_[a-z0-9_]+)\b')


def 있는것(뿌리: Path):
    파일 = set()
    for f in 뿌리.rglob("*"):
        if ".git" in f.parts:
            continue
        if f.is_file() and f.suffix in (".py", ".sh"):
            파일.add(f.name)
    만든이름 = set()
    for 꼴 in LOOK_SH:
        for f in 뿌리.glob(꼴):
            try:
                글 = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for 줄 in 글.split("\n"):
                m = 만든것.match(줄)
                if m:
                    만든이름.add(m.group(1))
    return 파일, 만든이름


def 찍는글(뿌리: Path):
    for 꼴 in LOOK_PY:
        for f in sorted(뿌리.glob(꼴)):
            try:
                글 = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for n, 줄 in enumerate(글.split("\n"), 1):
                if "print(" in 줄 and not 줄.lstrip().startswith("#"):
                    for m in QUOTED.finditer(줄):
                        yield f, n, m.group(1), 줄
    for 꼴 in LOOK_SH:
        for f in sorted(뿌리.glob(꼴)):
            try:
                글 = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for n, 줄 in enumerate(글.split("\n"), 1):
                if SAY_SH.match(줄):
                    for m in QUOTED.finditer(줄):
                        yield f, n, m.group(1), 줄


def 본다(뿌리: Path):
    파일, 만든이름 = 있는것(뿌리)
    걸린것 = []
    본자리 = set()
    for f, n, 글, 온줄 in 찍는글(뿌리):
        if 면제 in 온줄:
            continue
        if not any(w in 글 for w in 지시말):
            continue
        for 이름 in 파일이름.findall(글):
            if 이름 not in 파일 and (f, n, 이름) not in 본자리:
                본자리.add((f, n, 이름))
                걸린것.append((f.relative_to(뿌리), n, 이름, "그런 파일이 없습니다"))
        for 이름 in 셸이름.findall(글):
            if 이름 not in 만든이름 and (f, n, 이름) not in 본자리:
                본자리.add((f, n, 이름))
                걸린것.append((f.relative_to(뿌리), n, 이름, "그 이름으로 만든 자리가 없습니다"))
    return 걸린것


if __name__ == "__main__":
    뿌리 = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else _repo_root()
    걸린것 = 본다(뿌리)
    if not 걸린것:
        sys.exit(0)
    print("  ⛔ 화면 글에서 «이렇게 하십시오»라고 적어 준 이름 %d 개가 실제로 없습니다." % len(걸린것))
    print("     적힌 대로 해도 아무 일이 안 납니다. 왜 안 됐는지 알 길이 없는 자리입니다.")
    print("     고침: 지금 쓰는 이름으로 글을 맞추거나, 저장소 밖의 것이면 줄 끝에 「이름검사: 밖의 것이다」 라고 적으십시오.")
    for p, n, 이름, 왜 in 걸린것:
        print("     · %s:%d  「%s」 — %s" % (p, n, 이름, 왜))
    sys.exit(1)
