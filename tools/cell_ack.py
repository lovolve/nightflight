#!/usr/bin/env python3
"""조종석 칸 확인 — 재는 값만 보고 그리는 칸에 «확인했다 · 끝냈다 · 일부러 둔다»를 적는다.

키를 이미 바꿨는데 «교체해야 할 키 3개»가 계속 떴다). 칸마다 명령을 따로 만들지 않고 이 명령 하나로 적는다.

사용:  ledger.sh 칸확인 <칸> "<대상>" "<무엇으로 확인했나>"
       ledger.sh 칸확인취소 <칸> "<대상>"
       ledger.sh 칸확인목록
칸:   비밀값(대상 = 파일)          키를 바꿨다 — 파일이 저장소 기록에 남아 있어도 «교체 필요»로 안 센다
      출시절차(대상 = 절차 이름)    그 신청 · 절차를 끝냈다
      스토어연결(대상 = 애플 | 구글) 연결하지 않고 직접 올린다
      넘긴가정(대상 = 가정 이름)    검증에서 넘긴 가정을 다시 봤고 그대로 간다
      표준(대상 = 기능 이름)        이 기능에는 표준 방식이 필요 없다
      따라잡기(대상 = 항목 이름)    지나간 단계의 이 항목은 하지 않는다
      컴퓨터(대상 = 메모리 | 저장공간 | 시뮬레이터)  오늘은 이대로 둔다(그날만 듣는다 — 내일 다시 잰다)
⛔ 근거가 없거나 «안 함 · 모름»이면 받지 않는다 — 확인하지 않은 것을 확인했다고 적지 않는다.
기록 꼴: 날 ⇥ 칸확인 ⇥ 칸 ⇥ 대상 ⇥ 근거  ·  날 ⇥ 칸확인취소 ⇥ 칸 ⇥ 대상 ⇥ (빈 칸)
"""
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

칸들 = ("비밀값", "출시절차", "스토어연결", "넘긴가정", "표준", "따라잡기", "컴퓨터")
그날만 = ("컴퓨터",)
빈근거 = ("안함", "안 함", "모름", "확인안함", "확인 안 함", "없음")


def _기록() -> Path:
    st = os.environ.get("NF_STATE") or ""
    if not st:
        sys.exit("  ⛔ 기록 자리를 찾지 못했습니다 — 야간비행에 등록한 폴더에서 ledger.sh 로 부르십시오.")
    return Path(st) / "ledger.tsv"


def _깨끗(v) -> str:
    return " ".join(str(v or "").replace("\t", " ").split())


def 읽기(줄들) -> dict:
    오늘 = date.today().isoformat()
    out = {}
    for c in 줄들:
        if len(c) > 3 and c[1] == "기준없이진행" and c[3].strip() == "표준" and c[2].strip():
            out.setdefault("표준", {})[c[2].strip()] = {"근거": "표준 없이 진행: " + (c[4].strip() if len(c) > 4 else ""), "날": c[0][:10]}
            continue
        if len(c) < 4 or c[1] not in ("칸확인", "칸확인취소"):
            continue
        칸, 대상 = c[2].strip(), c[3].strip()
        if 칸 not in 칸들 or not 대상:
            continue
        if c[1] == "칸확인취소":
            out.get(칸, {}).pop(대상, None)
            continue
        if 칸 in 그날만 and c[0][:10] != 오늘:
            continue
        out.setdefault(칸, {})[대상] = {"근거": c[4].strip() if len(c) > 4 else "", "날": c[0][:10]}
    return {k: v for k, v in out.items() if v}


def 같은대상(적은: str, 보이는: str) -> bool:
    a, b = " ".join(str(적은 or "").split()), " ".join(str(보이는 or "").split())
    if not a or not b:
        return False
    return a == b or (b.startswith(a) and b[len(a):][:2] in (" —", " ·", " ("))


def 확인됨(d: dict, 칸: str, 대상: str) -> bool:
    return any(같은대상(k, 대상) for k in (d.get(칸) or {}))


def main(a) -> int:
    if not a or a[0] not in ("적기", "취소", "목록"):
        sys.exit(__doc__)
    lp = _기록()
    if a[0] == "목록":
        try:
            줄들 = [l.split("\t") for l in lp.read_text(encoding="utf-8").splitlines()]
        except OSError:
            줄들 = []
        d = 읽기(줄들)
        if not d:
            print("  조종석 칸에 적은 확인이 없습니다.")
        for 칸, xs in d.items():
            for 대상, v in xs.items():
                print(f"  {칸} · {대상} — {v['근거']} ({v['날']})")
        return 0
    if len(a) < 3 or (a[0] == "적기" and len(a) < 4):
        sys.exit(__doc__)
    칸, 대상 = _깨끗(a[1]), _깨끗(a[2])
    if 칸 not in 칸들:
        sys.exit(f"  ⛔ 모르는 칸입니다: {칸} — 쓸 수 있는 칸: {' · '.join(칸들)}")
    if not 대상:
        sys.exit("  ⛔ 대상이 비었습니다 — 어느 파일 · 절차 · 기능인지 적으십시오.")
    with open(lp, "a", encoding="utf-8") as f:
        if a[0] == "취소":
            f.write("\t".join([date.today().isoformat(), "칸확인취소", 칸, 대상, ""]) + "\n")
            print(f"  · 조종석 «{칸} · {대상}» 확인을 거뒀습니다 — 다시 문제로 보입니다.")
            return 0
        근거 = _깨끗(a[3])
        if not 근거 or 근거.replace(" ", "") in [x.replace(" ", "") for x in 빈근거]:
            sys.exit("  ⛔ 무엇으로 확인했는지 적어야 합니다 — 확인하지 않은 것은 적지 않습니다.")
        f.write("\t".join([date.today().isoformat(), "칸확인", 칸, 대상, 근거]) + "\n")
    print(f"  · 조종석 «{칸} · {대상}»을 확인한 것으로 적었습니다(근거: {근거})"
          + (" — 오늘만 듣습니다." if 칸 in 그날만 else "."))
    _닿는일(f"{대상} {근거}", 대상, "출시 절차" if 칸 == "출시절차" else "")
    return 0


def _닿는일(글: str, 뺄: str, 뺄종류: str = "") -> None:
    try:
        import open_items
        open_items.main(["닿는일", 글, 뺄, 뺄종류])
    except SystemExit:
        pass
    except Exception:
        pass


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
