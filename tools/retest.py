#!/usr/bin/env python3
"""단계를 바꾸지 않고 테스트 칸을 깐다 — 이미 출시했거나 테스트 단계를 거치지 않은 제품에서 «테스트 돌려줘»를 받을 때."""
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan


def main() -> int:
    if not os.environ.get("NF_STATE"):
        sys.exit("  ⛔ 기록 자리를 찾지 못했습니다 — 야간비행에 등록한 폴더에서 ledger.sh 로 부르십시오.")
    plan.잠그기()
    n = plan.단계기본깔기("5")
    if not n:
        n = plan.단계기본깔기("5", 빠진것만=True)
    오늘 = date.today().isoformat()
    전부 = plan.읽기()
    다시 = 0
    for r in 전부:
        if r["단계"] == "5" and r["출처"] == "단계 기본" and r["상태"] == "완료" and r["바뀐날"] != 오늘:
            r["상태"], r["바뀐날"] = "시작 전", 오늘
            다시 += 1
    if 다시:
        plan.쓰기(전부)
    rows = [r for r in plan.읽기() if r["단계"] == "5"]
    if not rows:
        sys.exit("  ⛔ 테스트 칸을 깔지 못했습니다 — 단계 기본 표(data/stage_defaults.tsv)를 찾지 못했습니다.")
    if n:
        print(f"  · 단계는 그대로 두고 테스트 칸을 깔았습니다(새 칸 {n}개).")
    else:
        print("  · 테스트 칸은 이미 깔려 있습니다 — 단계는 그대로입니다.")
    if 다시:
        print(f"  · 지난번에 끝낸 테스트 칸 {다시}개를 다시 열었습니다 — 이번에 다시 돌립니다.")
    남 = [r for r in rows if r["상태"] != "완료"]
    print(f"  · 테스트 칸 {len(rows)}개 중 남은 것 {len(남)}개:")
    for r in 남:
        print(f"    - {r['기능']} / {r['세부기능']} ({r['상태']})")
    print("  [모델] «AI가 하는 테스트»부터 nightflight:5-test 기술의 방법대로 하나씩 하십시오. 단계를 바꾸지 마십시오(ledger.sh 단계 를 부르지 않습니다).")
    print("         하나를 끝내면 ledger.sh 세부상태 \"AI가 하는 테스트\" \"<항목>\" 완료 \"<무엇으로 확인했나>\" 로 적습니다. «직접 하실 테스트»는 사용자에게 넘깁니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
