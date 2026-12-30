#!/usr/bin/env python3
"""열린 일 한곳 — 조종석에서 «무엇을 적어야 사라지는» 줄을 모으고, 줄마다 그 줄을 닫는 기록 명령을 붙인다.

조종석 줄마다 한 종류만 보고 닫혔다. 다른 대화가 구글 로그인 공개 확인을 «끝냄»으로만 적어 «출시 준비» 줄이 그대로였다.
⭐ 닫힘 판정을 한 종류로 합치지 않는다 — 줄마다 뜻이 다르다(풀림 = 이제 돈다 · 없어짐 = 안 하기로 함).
   대신 무엇을 끝냈다고 적는 «그 순간»에, 낱말이 겹치는 다른 열린 줄과 그 줄을 닫는 정확한 명령을 모델에게 보인다.

사용:  ledger.sh 닿는일 "<끝낸 일 글>"     (됐다 · 끝냄 · 칸확인 · 세부상태 완료 · 기다림끝 · 풀림 뒤에 기록 도구가 부른다)
       ledger.sh 열린일 ["<항목 이름>"]    (조종석 지시문이 부른다 — 이름을 주면 그 항목을 닫는 명령만)
"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

흔한말 = set("""스토어 앱스토어 플레이 확인 기능 화면 하기 고치기 고침 출시 테스트 직접 사람 기록 조종석 남은 남은것 있는 없는 하는 그대로 다시 실제 모든
이번 지금 위해 같은 같이 넣기 넣고 보기 보고 확인함 확인하기 정하기 정한다 한다 했다 됐다 끝냄 완료 문제 경우 때문 다른 대화 이후 오늘
뒤에 앞에 무엇 어느 그것 이것 여부 상태 단계 기다림 시작 처리 결과 근거 필요 사용자 야간비행 nightflight""".split())


def _낱말(글: str) -> list:
    out = []
    for w in re.split(r"[^0-9A-Za-z가-힣.]+", 글 or ""):
        w = w.strip(".")
        if len(w) >= 2 and w not in 흔한말 and w not in out:
            out.append(w)
    return out


def _줄들(st: Path) -> list:
    try:
        return [(l.split("\t") + [""] * 7)[:7] for l in (st / "ledger.tsv").read_text(encoding="utf-8").splitlines() if "\t" in l]
    except OSError:
        return []


def _겹(a: str, b: str) -> bool:
    return bool(a) and bool(b) and (a in b or b in a)


def 모으기(st: Path) -> list:
    rows = _줄들(st)
    out = []
    done = [r[2] for r in rows if r[1] == "끝냄" and r[2].strip() and r[3] != "정확"]
    exact = {r[2] for r in rows if r[1] == "끝냄" and r[2].strip() and r[3] == "정확"}
    gone = [r[2] for r in rows if r[1] == "없어짐" and r[2].strip()]
    seen = set()
    for r in rows:
        if r[1] == "남은것" and r[2] not in seen and r[2] not in exact and not any(k in r[2] for k in done + gone):
            seen.add(r[2])
            out.append({"종류": "남은 것", "이름": r[2], "명령": f'ledger.sh 끝냄 "{r[2]}"'})
    ended = [r[2] for r in rows if r[1] == "기다림끝" and r[2].strip() and r[3] != "정확"]
    ended_exact = {r[2] for r in rows if r[1] == "기다림끝" and r[2].strip() and r[3] == "정확"}
    for r in rows:
        if r[1] == "기다림" and r[2].strip() and r[2] not in ended_exact and not any(_겹(k, r[2]) for k in ended):
            out.append({"종류": "기다리는 신청", "이름": r[2], "명령": f'ledger.sh 기다림끝 "{r[2]}"'})
    fixed = [r[2] for r in rows if r[1] in ("풀림", "없어짐") and r[2].strip()]
    for r in rows:
        if r[1] == "못함" and r[2].strip() and not any(k in r[2] for k in fixed):
            out.append({"종류": "방법 찾는 중", "이름": r[2], "명령": f'ledger.sh 풀림 "{r[2]}"'})
    import json
    import cell_ack
    try:
        g = json.loads((st / "board" / "gates.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        g = {}
    확인 = cell_ack.읽기(rows)
    waits = [r[2] for r in rows if r[1] == "기다림" and r[2].strip()]
    names, 모름 = [], set()
    for k in ("걸림", "제출뒤", "모름", "오늘신청", "날짜없음"):
        for x in g.get(k) or []:
            n = x.get("이름", "") if isinstance(x, dict) else ""
            if n and n not in names and not cell_ack.확인됨(확인, "출시절차", n) and not any(_겹(w, n) for w in waits):
                names.append(n)
                if k == "모름":
                    모름.add(n)
    for n in names:
        if n in 모름:
            out.append({"종류": "출시 절차", "이름": n, "명령": 'ledger.sh 앱설정묻기 — 나오는 질문에 답하면 이 절차가 걸리는지 정해집니다(«칸확인»으로 닫지 않습니다)'})
        else:
            out.append({"종류": "출시 절차", "이름": n, "명령": f'ledger.sh 칸확인 출시절차 "{n}" "<무엇으로 확인했나>"'})
    try:
        os.environ.setdefault("NF_STATE", str(st))
        import plan
        for p in plan.읽기():
            if p.get("상태") and p["상태"] != "완료":
                out.append({"종류": "설계표", "이름": f'{p["기능"]} › {p["세부기능"]}',
                            "명령": f'ledger.sh 세부상태 "{p["기능"]}" "{p["세부기능"]}" 완료 "<무엇으로 확인했나>"'})
    except Exception:
        pass
    닫음 = [r[2] for r in rows if r[1] == "검증닫음" and r[2].strip()]
    for r in rows:
        if r[1] == "검증" and r[4] == "치명적" and not any(k in r[2] for k in 닫음):
            out.append({"종류": "주요 문제", "이름": r[2], "명령": f'ledger.sh 검증닫기 "{r[2]}" "<사용자가 어떻게 하기로 했나>"'})
    if any(r[1] == "단계" for r in rows):
        try:
            import stage_end
            for k, 이름 in stage_end.진단질문칸.items():
                if 이름 in stage_end.앱설정빈것(st / "ledger.tsv", {k: 이름}):
                    out.append({"종류": "제품 질문", "이름": 이름, "명령": f'ledger.sh 앱설정 {k} "<답 — 코드와 정한 것에 없으면 사용자에게 묻는다>"'})
        except Exception:
            pass
    문구 = {}
    try:
        for l in (st / "item-labels.tsv").read_text(encoding="utf-8").splitlines():
            c = l.split("\t")
            if len(c) > 1 and c[1].strip() and not l.startswith("#"):
                문구[c[0]] = c[1].strip()
    except OSError:
        pass
    for it in out:
        it["화면"] = 문구.get(it["이름"], "")
    return out


def 닿는(글: str, items: list, 뺄="", 뺄종류="") -> list:
    글말 = _낱말(글)
    if not 글말:
        return []
    점수 = []
    for it in items:
        if (뺄 and it["이름"] == 뺄) or (뺄종류 and it["종류"] == 뺄종류):
            continue
        if it["종류"] in ("출시 절차", "기다리는 신청", "주요 문제", "제품 질문"):
            continue
        이름말 = _낱말(it["이름"].split("›")[-1] if it["종류"] == "설계표" else it["이름"])
        hit = [w for w in 이름말 if w in 글 or any(w in g or (len(g) >= 3 and g in w) for g in 글말)]
        if len(hit) >= 2:
            점수.append((len(hit), it))
    점수.sort(key=lambda x: -x[0])
    return [it for _, it in 점수[:6]]


def _st() -> Path:
    st = os.environ.get("NF_STATE") or ""
    if not st:
        sys.exit("  ⛔ 기록 자리를 찾지 못했습니다 — 야간비행에 등록한 폴더에서 ledger.sh 로 부르십시오.")
    return Path(st)


def main(a) -> int:
    if not a or a[0] not in ("닿는일", "열린일"):
        sys.exit(__doc__)
    st = _st()
    items = 모으기(st)
    if a[0] == "닿는일":
        xs = 닿는(a[1] if len(a) > 1 else "", items, 뺄=a[2] if len(a) > 2 else "", 뺄종류=a[3] if len(a) > 3 else "")
        if xs:
            print("  [모델] 방금 끝낸 일과 낱말이 겹치는 열린 줄이 조종석에 있습니다 — 같은 일이면 아래 명령으로 그 줄도 닫으십시오(아니면 그대로 둡니다):")
            for it in xs:
                print(f"         · [{it['종류']}] {it['이름'][:100]}")
                print(f"           {it['명령']}")
        return 0
    이름 = a[1] if len(a) > 1 else ""
    xs = [it for it in items if not 이름 or _겹(이름, it["이름"]) or _겹(이름, it["화면"])] if 이름 else items
    if 이름 and not xs:
        xs = 닿는(이름, items)
    if not xs:
        print(f"  · «{이름}»에 해당하는 열린 줄이 기록에 없습니다 — 이 줄은 기록이 아니라 실제 상태(파일 · 컴퓨터 · 코드)를 다시 재서 닫힙니다." if 이름
              else "  · 열린 줄이 없습니다.")
        return 0
    for it in xs:
        print(f"  [{it['종류']}] {it['이름'][:120]}")
        print(f"     닫는 명령: {it['명령']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
