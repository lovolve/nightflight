#!/usr/bin/env python3
"""야간비행 도구"""
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _root
from lint_done_unclosed import git

보일수 = 5
다시알릴커밋 = 5


def 안끝난칸(plan) -> list:
    out = [r for r in plan.읽기() if r["단계"] in ("4", "7") and r["상태"] not in ("완료", "넘어감") and r.get("출처") != "단계 기본"]
    return sorted(out, key=lambda r: r["이름표"] != "독립 확인 실패")


def 빈질문(ledger: Path) -> list:
    import stage_end
    값 = {}
    for l in ledger.read_text(encoding="utf-8", errors="replace").splitlines():
        c = l.split("\t")
        if len(c) > 3 and c[1] == "앱설정":
            값[c[2]] = c[3].strip()
    return [(k, v, 값.get(k) or "답 없음") for k, v in stage_end.앱설정칸.items() if 값.get(k, "") in ("", "모름")]


def main() -> int:
    try:
        st = _root.state_dir()
        ledger, 표 = st / "ledger.tsv", st / "plan.tsv"
        if not ledger.is_file() or not 표.is_file():
            return 0
        repo = git(st, "rev-parse", "--show-toplevel").strip()
        head = git(Path(repo), "rev-parse", "HEAD").strip() if repo else ""
        if not head:
            return 0
        repo, 오늘 = Path(repo), date.today().isoformat()
        본표 = _root.sys_path(st, "plan_behind_seen")
        본 = (본표.read_text(encoding="utf-8").split() + ["", ""])[:2] if 본표.is_file() else ["", ""]
        if 본[0] == 오늘:
            쌓임 = git(repo, "rev-list", "--count", f"{본[1]}..HEAD").strip() if 본[1] else ""
            if 쌓임.isdigit() and int(쌓임) < 다시알릴커밋:
                return 0
        끝때 = git(repo, "show", "-s", "--format=%ct", "HEAD").strip()
        if not 끝때.isdigit():
            return 0
        끝날 = date.fromtimestamp(int(끝때)).isoformat()
        파일낡음 = int(끝때) > 표.stat().st_mtime + 600
        os.environ["NF_STATE"] = str(st)
        import plan
        칸 = [r for r in 안끝난칸(plan) if 파일낡음 or (r["바뀐날"] and r["바뀐날"] < 끝날)]
        질문 = 빈질문(ledger) if 칸 else []
        import stage_end
        번 = stage_end.지금(ledger)
        단계 = stage_end.단계들[번] if 번 is not None else "없음"
    except Exception:
        return 0
    if not 칸:
        return 0
    try:
        본표.write_text(f"{오늘} {head}\n", encoding="utf-8")
    except OSError:
        pass
    print(f"  🟡 커밋이 쌓였는데 설계표의 {len(칸)}칸이 그 전 그대로입니다 — 조종석이 옛 진척을 보이고 있을 수 있습니다")
    for r in 칸[:보일수]:
        print(f"    · {r['기능']} / {r['세부기능']} — {r['상태']}" + (f" ({r['이름표']})" if r["이름표"] else ""))
    if len(칸) > 보일수:
        print(f"    · 이 밖에 {len(칸) - 보일수}개 (ledger.sh 설계표)")
    if 질문:
        print("    · 제품 질문: " + " · ".join(f"{이름}({지금}) = 앱설정 {k}" for k, 이름, 지금 in 질문))
    print("  [모델] 위 칸마다 코드와 시험을 열어 지금 상태로 고치십시오: ledger.sh 세부상태 \"<기능>\" \"<세부기능>\" <완료|진행 중> \"코드에 있음: <파일 경로>\" — 이렇게 적으면 표준방식 · 합격 기준이 없어도 받습니다.")
    print("  [모델] 돌려 보지 못했으면 «진행 중»입니다. 그대로인 칸도 같은 상태로 다시 적으십시오 — 조종석에 «맞춘 날»이 바뀝니다. «커밋만 늘었다»고 넘기지 말고 코드를 여십시오.")
    print(f"  [모델] 기록된 단계는 «{단계}»입니다. 지금 하는 일이 그 뒤 단계면 함께 맞추십시오: ledger.sh 단계 \"<번호>. <이름>\" --이유 \"<사용자가 시킨 말>\"")
    print("  [모델] «독립 확인 실패»는 고쳤으면 «완료»로 다시 적으십시오. 확인 담당 AI가 다시 봅니다. 안 고쳤으면 그대로 둡니다.")
    print("  [모델] 새로 만든 기능이 표에 없으면 ledger.sh 세부기능 으로 더하십시오. 제품 질문은 코드와 «정한 것»에 답이 있으면 앱설정으로 적고, 없으면 사용자에게 물으십시오.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
