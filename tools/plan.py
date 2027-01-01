#!/usr/bin/env python3
"""설계표 — 단계 → 기능 → 세부기능 «자리»를 먼저 만들고, 그 자리의 상태를 채운다.

설계 단계에서 단계마다 필요한 기능을, 기능마다 세부기능을 정해 자리를 먼저 만든다.
진행 상황은 그 자리를 채워 가며 «몇 개 중 몇 개를 마쳤나»로 보인다.
끝낸 일의 자세한 근거는 조종석에 싣지 않고, 확인을 요청할 때 대화창에서 쓴다.

칸 (`<상태 폴더>/plan.tsv`):
  단계 ⇥ 기능 ⇥ 세부기능 ⇥ 상태 ⇥ 이름표 ⇥ 출처 ⇥ 바뀐날
  상태 = 시작 전 | 진행 중 | 완료 | 확인 필요 | 방법 찾는 중 | 넘어감(확인 단계만)   
  이름표 = 확인 필요 · 방법 찾는 중일 때만, 문장이 아닌 짧은 이름표
  출처 = 기본(data/sub_features.tsv 에서 깔림) | 기획(사용자 기획으로 더함)

쓰는 법:
  plan.py 기능추가 <단계 0~8> <기능> [세부기능 ...]   세부기능을 안 주면 기본 표에서 깐다
  plan.py 세부기능 <단계 0~8> <기능> <세부기능>      사용자 기획으로 하나 더한다
  plan.py 세부빼기 <기능> <세부기능>
  plan.py 세부이름 <기능> <옛 이름> <새 이름>   화면 요소도 같이 옮기고, 아직 옮기지 않은 조종석 표시도 새 이름으로 받는다
  plan.py 세부상태 <기능> <세부기능> <상태> [이름표]
  plan.py 세부상태 <기능> <세부기능> 완료 "<무엇으로 확인했나>"   ⭐ 확인 방법이 없으면 「확인 필요 · 확인 안 함」으로 적힌다
  plan.py 설치전 <기능> <세부기능> "<근거 — 어느 파일 · 어느 시험>"   개발 중간에 깐 앱 — 이미 만든 것을 «완료»로(근거는 출처 칸에)
  plan.py 설치전확인 <기능> <세부기능> "<무엇으로 확인했나>"           사람이 확인하면 완료
  plan.py 화면 <화면> "<설명>"  ·  화면요소 <화면> "<보이는 것>" <기능> [세부기능]  ·  화면이동 <화면> <다음 화면> "<무엇을 하면>"
  plan.py 화면요소빼기 <화면> "<요소 설명>"   없어진 방식의 요소를 뺀다(뒤 요소의 번호를 당긴다)
  plan.py 화면종류 <화면> 폰|모니터|메일
  plan.py 화면이름 <화면> "<풀어 쓴 이름>"        ⭐ «키 메일»처럼 줄인 이름 대신 «라이선스 키가 담긴 메일»
  plan.py 화면언제 <화면> "<사용자가 언제 이 화면을 보나>"
  plan.py 화면하는일 <화면> "<사용자가 여기서 하는 일>"
  plan.py 화면갈림 <화면> "<이 화면 뒤에 갈리는 물음>"   갈리는 물음 — 이동 조건은 «예» · «아니오 · …»로 다시 적는다(같은 두 화면을 다시 적으면 조건만 바뀐다)
  plan.py 화면상태 <화면> "<상태>" ["<다음 상태로 가는 때>"] [나쁨]   상태머신 — 적은 순서대로 잇는다. 시간 · 결제로 같은 것이 바뀌는 화면에만
  plan.py 화면일 "<하는 일>" "<언제 — 비워도 됨>" <화면> [<화면|화면>] …   사용자가 하는 일 하나와 그때 지나는 화면 차례
                                                               «|» 는 «또는»(한 자리에서 갈리는 화면). 같은 이름을 다시 적으면 덮어쓴다
  plan.py 화면일빼기 "<하는 일>"
  plan.py 화면빼기 "<화면>" "<왜 — 없앤 화면 등>"
  plan.py 기능빼기 "<기능>" "<왜 — 없앤 기능 · 합친 기능 등>"
  plan.py 화면문제 <화면> "<«지금 하실 일»에 뜨는 글의 앞부분>"   이 문제가 어느 화면 이야기인가 — 개발 단계 그림에 빨간 점
  plan.py 보기
"""
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _root as _root_mod

상태들 = ["시작 전", "진행 중", "완료", "확인 필요", "방법 찾는 중", "넘어감"]
직접확인말 = "직접 테스트 (조종석)"
넘긴확인말 = "확인 없이 진행 (조종석)"
이름표필요 = {"확인 필요", "방법 찾는 중"}
def _미확인말():
    v = os.environ.get("UNVERIFIED_TOKENS")
    if v:
        return v.split()
    import re as _re
    t = (Path(__file__).resolve().parent.parent / "bin" / "ledger.sh").read_text(encoding="utf-8")
    m = _re.search(r'^UNVERIFIED_TOKENS="([^"]*)"', t, _re.M)
    return m.group(1).split() if m else ["안함", "안봄", "못봄", "못봤", "못했", "못함", "못확인", "미확인"]


미확인말 = _미확인말()
단계이름 = ["진단", "기획", "검증", "설계", "개발", "테스트", "출시", "수정", "출시후"]
_DATA = Path(__file__).resolve().parent.parent / "data" / "sub_features.tsv"


def _file():
    v = os.environ.get("NF_STATE")
    return (Path(v) if v else _root_mod.state_dir()) / "plan.tsv"


옛테스트묶음 = {"AI가 하는 확인": "AI가 하는 테스트", "직접 하실 확인": "직접 하실 테스트"}


def 읽기():
    p = _file()
    if not p.exists():
        return []
    out = []
    for l in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if not l or l.startswith("#"):
            continue
        c = (l.split("\t") + [""] * 7)[:7]
        if c[0] == "5":
            c[1] = 옛테스트묶음.get(c[1], c[1])
        out.append({"단계": c[0], "기능": c[1], "세부기능": c[2], "상태": c[3] or "시작 전",
                    "이름표": c[4], "출처": c[5], "바뀐날": c[6]})
    return out


def 잠그기():
    if globals().get("_잠금") is not None:
        return
    try:
        import fcntl
        p = _file()
        p.parent.mkdir(parents=True, exist_ok=True)
        global _잠금
        _잠금 = open(p.with_name("plan.tsv.lock"), "a")
        fcntl.flock(_잠금, fcntl.LOCK_EX)
    except Exception:
        pass


def 쓰기(rows):
    p = _file()
    p.parent.mkdir(parents=True, exist_ok=True)
    head = "# 설계표 — 단계 ⇥ 기능 ⇥ 세부기능 ⇥ 상태 ⇥ 이름표 ⇥ 출처 ⇥ 바뀐날 (tools/plan.py 가 쓴다)\n"
    body = "".join("\t".join([r["단계"], r["기능"], r["세부기능"], r["상태"], r["이름표"],
                              r["출처"], r["바뀐날"]]) + "\n" for r in rows)
    tmp = p.with_suffix(".tmp%d" % os.getpid())
    tmp.write_text(head + body, encoding="utf-8")
    tmp.replace(p)


def 기본표():
    if not _DATA.exists():
        return {}
    t = {}
    for l in _DATA.read_text(encoding="utf-8").splitlines():
        if not l or l.startswith("#") or "\t" not in l:
            continue
        f, s = l.split("\t")[:2]
        t.setdefault(f.strip(), []).append(s.strip())
    return t


def _단계(v):
    if v not in [str(i) for i in range(9)]:
        sys.exit(f"  ⛔ 단계는 0~8 숫자입니다: {v}")
    return v


def _이름(v, 무엇):
    v = (v or "").strip()
    if not v:
        sys.exit(f"  ⛔ {무엇} 이름이 비었습니다")
    if "·" in v or "\t" in v:
        sys.exit(f"  ⛔ {무엇} 이름에 가운뎃점(·)이나 탭을 쓰지 않습니다: {v}")
    return v



_출시준비말 = ("공개", "배포", "설정 켜기", "심사", "값 넣기", "브랜드 확인", "스토어 등록", "제출", "계정 만들기")
_개발이유 = ""


def _출시준비인가(단계, 이름):
    if str(단계) != "4" or _개발이유:
        return None
    return next((w for w in _출시준비말 if w in 이름), None)


def _출시준비막기(단계, 기능, 세부):
    w = _출시준비인가(단계, 세부)
    if w:
        sys.exit(f"  ⛔ 「{세부}」는 만드는 일이 아니라 출시 준비로 보입니다(«{w}»). 개발 단계에 넣으면 다 만들어도 개발 완료율이 안 찹니다.\n"
                 f"     출시 단계에 넣으십시오: ledger.sh 세부기능 6 \"{기능}\" \"{세부}\"\n"
                 f"     정말 만드는 일이면 까닭을 붙이십시오: … --개발이유 \"<까닭>\"")

_판매뒤말 = re.compile(r"구매|판매 뒤|출시 뒤|첫 결제")


def 추후인가(상태, 이름표="", 때있음=False):
    return 상태 not in ("완료", "넘어감") and (때있음 or bool(_판매뒤말.search(str(이름표 or ""))))


def 직접인가(상태, 이름표=""):
    return 상태 == "확인 필요" and bool(re.match(r"(직접|사람 확인)", str(이름표 or "").strip()))


def _기본챙기기(기능, rows):
    표 = 기본표()
    if 기능 in 표:
        있음 = {r["세부기능"] for r in rows if r["기능"] == 기능}
        빠짐 = [x for x in 표[기능] if x not in 있음]
        if 빠짐:
            print(f"  [모델] 「{기능}」 기본 세부기능 중 아직 없는 것: {' · '.join(빠짐)} — 이 제품에 필요하면 더하고, 필요 없으면 사용자에게 한 줄로 알리십시오.")
        return
    if 표:
        print(f"  [모델] 「{기능}」은 기본 세부기능 표의 이름과 정확히 같지 않습니다. 표에 같은 뜻의 기능이 있으면(예: 회원 · 계정 → 로그인) "
              f"그 기능의 세부기능 중 빠진 것을 이 기능에 더하십시오: ledger.sh 세부기능 4 \"{기능}\" <세부기능>. 표의 기능: {' · '.join(표)}")


def 기능추가(단계, 기능, 세부들):
    단계, 기능 = _단계(단계), _이름(기능, "기능")
    rows = 읽기()
    있는 = {(r["기능"], r["세부기능"]) for r in rows}
    출처 = "기획"
    if not 세부들:
        세부들 = 기본표().get(기능, [])
        출처 = "기본"
        if not 세부들:
            sys.exit(f"  ⛔ 「{기능}」의 기본 세부기능이 없습니다. 세부기능을 같이 적어 주십시오:\n"
                     f"     plan.py 기능추가 {단계} {기능} <세부기능> <세부기능> …\n"
                     f"     기본 표에 같은 뜻의 기능이 있으면 그 이름으로 넣거나 그 세부기능을 같이 적으십시오: {' · '.join(기본표())}")
    더함 = []
    for s in 세부들:
        s = _이름(s, "세부기능")
        if (기능, s) in 있는:
            continue
        _출시준비막기(단계, 기능, s)
        rows.append({"단계": 단계, "기능": 기능, "세부기능": s, "상태": "시작 전", "이름표": "",
                     "출처": 출처 + (f" · 개발이유: {_개발이유}" if _개발이유 and str(단계) == "4" and any(w in s for w in _출시준비말) else ""),
                     "바뀐날": date.today().isoformat()})
        더함.append(s)
    쓰기(rows)
    print(f"  · 설계표 [{단계이름[int(단계)]}] {기능} — 세부기능 {len(더함)}개 자리를 만들었습니다"
          + (" (기본 표에서)" if 출처 == "기본" else ""))
    _기본챙기기(기능, rows)
    for s in 더함:
        print(f"      ○ {s}")


_단계기본 = Path(__file__).resolve().parent.parent / "data" / "stage_defaults.tsv"
_확인상태 = {"봤음": ("완료", "직접 봤음"), "안됨": ("확인 필요", "안 됨"), "폰필요": ("확인 필요", "진짜 휴대폰 필요"),
            "됨": ("완료", "됨"), "남음": ("시작 전", ""), "막힘": ("방법 찾는 중", "막힘"),
            "고침": ("완료", "고침"), "고치는중": ("진행 중", ""), "모름": ("확인 필요", "원인 모름"),
            "읽음": ("진행 중", ""), "답초안": ("진행 중", ""), "올림": ("완료", "올림")}


def _앱조건():
    try:
        import gates as _g
        축, 때 = {}, {}
        _g._load(축, 때, str(_file().with_name("ledger.tsv")), 1, 2, 3, 0)
        _g._load(축, 때, os.environ.get("PERSON") or "", None, 1, 2, 0)
        return _g._judger(축, set(축))
    except Exception:
        return lambda 조건: "모름"


def 단계기본깔기(단계, 빠진것만=False):
    단계 = _단계(str(단계))
    rows = 읽기()
    if (any(r["단계"] == 단계 for r in rows) and not 빠진것만) or not _단계기본.exists():
        return 0
    있음 = {(r["기능"], r["세부기능"]) for r in rows if r["단계"] == 단계}
    오늘 = date.today().isoformat()
    n = 0
    맞나 = _앱조건()
    for l in _단계기본.read_text(encoding="utf-8").splitlines():
        c = l.split("\t")
        if len(c) >= 3 and c[0] == 단계:
            조건 = c[5].strip() if len(c) > 5 else ""
            if 조건:
                꼭 = 조건.startswith("?")
                판정 = 맞나(조건.lstrip("?").strip())
                if 판정 == "안걸림" or (꼭 and 판정 != "걸림"):
                    continue
            처음 = c[3].strip() if len(c) > 3 and c[3].strip() in 상태들 else "시작 전"
            if (c[1].strip(), c[2].strip()) in 있음:
                continue
            rows.append({"단계": 단계, "기능": c[1].strip(), "세부기능": c[2].strip(), "상태": 처음,
                         "이름표": c[4].strip() if len(c) > 4 else "", "출처": "단계 기본", "바뀐날": 오늘})
            n += 1
    if not n:
        return 0
    쓰기(rows)
    lp = _file().with_name("ledger.tsv")
    if lp.exists():
        for l in lp.read_text(encoding="utf-8").splitlines():
            c = l.split("\t")
            if len(c) > 5 and c[1] == "단계확인" and c[5].strip() == 단계:
                단계확인잇기(단계, c[2], c[4].strip(), 조용히=True)
    print(f"  · 설계표 [{단계이름[int(단계)]}] 기본 자리 {n}개를 깔았습니다")
    return n


def 단계확인잇기(단계, 무엇, 상태, 조용히=False):
    단계 = _단계(str(단계))
    무엇 = (무엇 or "").replace("·", ",").replace("\t", " ").strip()[:60]
    if not 무엇 or 상태 not in _확인상태:
        return
    rows = 읽기()
    st, 표 = _확인상태[상태]
    hit = [r for r in rows if r["단계"] == 단계 and r["세부기능"] == 무엇]
    if not hit:
        첫 = next((r["기능"] for r in rows if r["단계"] == 단계), None)
        if not 첫:
            return
        rows.append({"단계": 단계, "기능": 첫, "세부기능": 무엇, "상태": st, "이름표": 표, "출처": "단계확인", "바뀐날": date.today().isoformat()})
    else:
        for r in hit:
            r["상태"], r["이름표"], r["바뀐날"] = st, 표, date.today().isoformat()
    쓰기(rows)
    if not 조용히:
        print(f"  · 조종석 설계표에도 적었습니다: {무엇} → {st}")


def 세부기능(단계, 기능, 세부):
    기능추가(단계, 기능, [세부])


def 세부옮김(기능, 세부, 새단계, 새기능=""):
    새단계 = _단계(str(새단계))
    새기능 = _이름(새기능, "기능") if (새기능 or "").strip() else 기능
    rows = 읽기()
    hit = [r for r in rows if r["기능"] == 기능 and r["세부기능"] == 세부]
    if not hit:
        sys.exit(f"  ⛔ 설계표에 「{기능} / {세부}」가 없습니다")
    if 새기능 != 기능 and any(r["기능"] == 새기능 and r["세부기능"] == 세부 for r in rows):
        sys.exit(f"  ⛔ 「{새기능} / {세부}」가 이미 있습니다")
    if str(새단계) == "4" and 새단계 != hit[0]["단계"]:
        _출시준비막기(새단계, 새기능, 세부)
    옛단계 = hit[0]["단계"]
    for r in hit:
        r["단계"], r["기능"], r["바뀐날"] = 새단계, 새기능, date.today().isoformat()
    쓰기(rows)
    if 새기능 != 기능:
        w = 언제읽기().get((기능, 세부))
        if w:
            세부언제(새기능, 세부, w["언제"], w.get("물음", ""), w.get("지금까지", ""))
        try:
            import acceptance as _ac
            g = _ac.기준표().get((기능, 세부))
            if g:
                _ac.기준적기(새기능, 세부, g["기준"], g["확인"])
        except Exception:
            pass
        _딸린줄치우기(기능, 세부)
    print(f"  · 옮겼습니다: [{단계이름[int(옛단계)]}] {기능} / {세부} → [{단계이름[int(새단계)]}] {새기능} / {세부} (상태 그대로)")


def _딸린줄치우기(기능, 세부=None, 새세부=None):
    for 이름, 세부칸 in (("plan-when.tsv", True), ("acceptance.tsv", True), ("plan-notes.tsv", False)):
        f = _file().with_name(이름)
        if not f.exists():
            continue
        if 세부 is not None and not 세부칸:
            continue
        줄, 바뀜 = [], False
        for l in f.read_text(encoding="utf-8").split("\n"):
            c = l.split("\t")
            맞 = (not l.startswith("#") and len(c) > 1 and c[0] == 기능
                  and (세부 is None or (세부칸 and c[1] == 세부)))
            if 맞 and 새세부 is not None:
                c[1] = 새세부; 줄.append("\t".join(c)); 바뀜 = True
            elif 맞:
                바뀜 = True
            else:
                줄.append(l)
        if 바뀜:
            t = f.with_name(f.name + ".새%d" % os.getpid())
            t.write_text("\n".join(줄), encoding="utf-8")
            os.replace(t, f)


def 세부빼기(기능, 세부):
    rows = 읽기()
    남 = [r for r in rows if not (r["기능"] == 기능 and r["세부기능"] == 세부)]
    if len(남) == len(rows):
        sys.exit(f"  ⛔ 설계표에 「{기능} / {세부}」가 없습니다")
    쓰기(남)
    _딸린줄치우기(기능, 세부)
    print(f"  · 설계표에서 뺐습니다: {기능} / {세부}")


def 세부이름(기능, 옛, 새):
    새 = (새 or "").strip()
    if not 새 or "\t" in 새 or "\n" in 새:
        sys.exit("  ⛔ 새 이름이 비었거나 줄바꿈이 있습니다")
    rows = 읽기()
    if any(r["기능"] == 기능 and r["세부기능"] == 새 for r in rows):
        sys.exit(f"  ⛔ 「{기능} / {새}」가 이미 있습니다")
    hit = [r for r in rows if r["기능"] == 기능 and r["세부기능"] == 옛]
    if not hit:
        sys.exit(f"  ⛔ 설계표에 「{기능} / {옛}」가 없습니다")
    for r in hit:
        r["세부기능"] = 새
    쓰기(rows)
    _딸린줄치우기(기능, 옛, 새세부=새)
    import independent_check
    independent_check.이름옮김(기능, 옛, 새)
    화 = _화면파일()
    if 화.exists():
        줄 = 화.read_text(encoding="utf-8").split("\n")
        for i, l in enumerate(줄):
            c = l.split("\t")
            if len(c) >= 5 and c[0] == "요소" and c[3] == 기능 and c[4] == 옛:
                c[4] = 새
                줄[i] = "\t".join(c)
        화.write_text("\n".join(줄), encoding="utf-8")
    lp = _file().with_name("ledger.tsv")
    if lp.exists():
        with open(lp, "a", encoding="utf-8") as f:
            f.write("\t".join([date.today().isoformat(), "세부이름", 기능, 옛, 새]) + "\n")
    print(f"  · 이름을 바꿨습니다: {기능} / {옛} → {새}")


def _지금이름(기능, 세부):
    lp = _file().with_name("ledger.tsv")
    if lp.exists():
        for l in lp.read_text(encoding="utf-8").splitlines():
            c = l.split("\t")
            if len(c) > 4 and c[1] == "세부이름" and c[2] == 기능 and c[3] == 세부:
                세부 = c[4]
    return 세부


def 조종석표시(기능, 세부, 누름):
    상태 = {"완료": "완료", "넘어감": "넘어감", "되돌리기": "시작 전"}.get(누름)
    if not 상태:
        sys.exit("  ⛔ 조종석 표시는 완료 · 넘어감 · 되돌리기 중 하나입니다")
    _세 = _지금이름(기능, 세부)
    _칸 = {r["단계"] for r in 읽기() if r["기능"] == 기능 and r["세부기능"] == _세}
    if _칸 == {"2"} and 상태 == "완료":
        sys.exit("  ⛔ 검증 항목은 조종석에서 넘어가기 · 되돌리기만 받습니다 — 확인한 결과는 대화에서 적습니다")
    세부상태(기능, _세, 상태, 직접확인말 if 상태 == "완료" else (넘긴확인말 if 상태 == "넘어감" and _칸 == {"2"} else ""), 사용자가눌렀다=True)


def 검증짝닫기(글, 까닭):
    짝 = set()
    for l in _file().with_name("ledger.tsv").read_text(encoding="utf-8").splitlines():
        c = l.split("\t")
        if len(c) > 4 and c[1] == "검증" and c[4] == "치명적" and 글 in c[2]:
            짝.add(c[2].split(" — ")[0].strip())
    for r in 읽기():
        if r["단계"] == "2" and r["세부기능"] in 짝 and r["상태"] not in ("완료", "넘어감"):
            세부상태(r["기능"], r["세부기능"], "완료", "가설과 다름 — 정한 것: " + 까닭)


def 코드근거(이름표) -> str:
    m = re.match(r"코드에 있음\s*[:：]\s*(.+)", (이름표 or "").strip())
    if not m:
        return ""
    뿌리 = _file().resolve().parent.parent
    for 낱 in re.split(r"[\s,·]+", m.group(1)):
        낱 = re.sub(r":\d+$", "", 낱.strip("`'\"()"))
        try:
            p = (뿌리 / 낱).resolve()
            if 낱 and p.is_file() and 뿌리 in p.parents and p.parent != _file().resolve().parent:
                return 낱
        except (OSError, ValueError):
            pass
    return ""


def _파일물음(기능, 세부):
    try:
        import independent_check
        independent_check.파일물음(기능, 세부)
    except Exception:
        pass


def 세부상태(기능, 세부, 상태, 이름표="", 사용자가눌렀다=False):
    if 상태 not in 상태들:
        sys.exit("  ⛔ 상태는 여섯 중 하나입니다: " + " · ".join(상태들))
    if 상태 == "넘어감" or 사용자가눌렀다:
        _칸 = {r["단계"] for r in 읽기() if r["기능"] == 기능 and r["세부기능"] == 세부}
        if _칸 and not _칸 <= {"2", "5"}:
            sys.exit(f"  ⛔ 「{세부}」는 검증 · 테스트 단계 항목이 아닙니다 — 넘어감과 조종석 표시는 그 두 단계에서만 받습니다")
    이름표 = (이름표 or "").strip()
    낮춤 = False
    준말 = 이름표
    _단 = {r["단계"] for r in 읽기() if r["기능"] == 기능 and r["세부기능"] == 세부}
    if 상태 == "완료" and _단 & {"1", "3"}:
        if not 이름표:
            sys.exit(f"  ⛔ 기획·설계의 «완료»에는 정한 내용이 필요합니다 — 「{세부}」을 무엇으로 정했나요?\n"
                     f"     plan.py 세부상태 \"{기능}\" \"{세부}\" 완료 \"<정한 내용 한 줄>\"")
    elif 상태 == "완료":
        if not 이름표 or any(t.lower() in 이름표.replace(" ", "").lower() for t in 미확인말):
            상태, 이름표, 낮춤 = "확인 필요", "확인 안 함", True
    if 상태 in 이름표필요 and not 이름표:
        sys.exit(f"  ⛔ 「{상태}」에는 짧은 이름표가 필요합니다 — 무엇을 확인하나 / 무엇이 막혔나.\n"
                 f"     문장이 아니라 이름표로 (예: 「알림 권한 문구」)")
    if 상태 not in 이름표필요 and 상태 != "완료" and not (상태 == "넘어감" and 이름표 == 넘긴확인말):
        이름표 = ""
    rows = 읽기()
    hit = [r for r in rows if r["기능"] == 기능 and r["세부기능"] == 세부]
    if not hit:
        sys.exit(f"  ⛔ 설계표에 「{기능} / {세부}」 자리가 없습니다. 먼저 자리를 만드십시오:\n"
                 f"     ledger.sh 세부기능 <단계 번호> \"{기능}\" \"{세부}\"")
    설치전 = all(str(r.get("출처", "")).startswith("설치 전") for r in hit)
    기본칸 = all(str(r.get("출처", "")) == "단계 기본" for r in hit)
    근거파일 = 코드근거(준말)
    이미있음 = (f"\n     ⭐ 이미 만든 기능이면 근거 파일을 붙여 바로 적으십시오:  ledger.sh 세부상태 \"{기능}\" \"{세부}\" \"{상태}\" \"코드에 있음: <파일 경로>\""
             + ("\n     (적으신 파일을 제품 폴더에서 찾지 못했습니다 — 제품 폴더부터의 경로로 적으십시오)" if 준말.startswith("코드에 있음") else ""))
    if not 근거파일 and not 설치전 and not 기본칸 and not 사용자가눌렀다 and 상태 in ("진행 중", "완료") and any(int(r["단계"]) in (4, 7) and r["상태"] != 상태 for r in hit):
        n = _출처있는표준수(기능)
        import acceptance as _ac
        if n is not None and n == 0 and not _ac.우회있나(기능, "표준"):
            sys.exit(f"  ⛔ 「{기능}」에 표준방식 확인이 없습니다 — 표준 없이 «{상태}» 상태로 옮기지 않습니다.\n"
                     f"     먼저 이 기능을 공식 문서 · 같은 기능의 앱으로 리서치해서 적으십시오:\n"
                     f"     ledger.sh 표준 \"<표준 방식 한 줄>\" \"<출처 — 어느 앱·어느 공식 문서>\" 공식문서|남이한것|돌려봄 \"{기능}\" \"<도구 조합>\" \"<실패 경우>\"\n"
                     f"     (「내기억」으로 적은 것 · 도구 조합이나 실패 경우가 없는 옛 줄은 세지 않습니다)\n"
                     f"     사용자가 선택지에서 «표준 없이 진행»을 고르셨으면:  ledger.sh 기준없이진행 \"{기능}\" 표준 \"<사용자가 고른 말>\"" + 이미있음)
        if any(r["단계"] in _ac.대상단계 for r in hit) and not _ac.기준(기능, 세부) and not _ac.우회있나(기능, "기준"):
            sys.exit(_ac.막는글(기능, 세부) + 이미있음)
        m = _연결따짐(기능)
        if m is False:
            sys.exit(f"  ⛔ 「{기능}」이 다른 기능과 어떻게 엮이는지 적혀 있지 않습니다 — 따져 보지 않고 «{상태}» 상태로 옮기지 않습니다.\n"
                     f"     엮이면:   ledger.sh 영향 \"{기능}\" \"<같이 바뀌는 기능>\" \"같은것을쓴다: <무엇>\" 리서치|표준|깨졌다\n"
                     f"     안 엮이면: ledger.sh 독립 \"{기능}\" \"<왜 다른 기능과 안 엮이나>\"" + 이미있음)
    독립대기 = False
    if 상태 == "완료" and not 낮춤 and not 사용자가눌렀다:
        try:
            import independent_check as _ic
            if _ic.대상인가(기능, 세부):
                _ic.대기적기(기능, 세부, 이름표)
                상태, 이름표, 독립대기 = "확인 필요", "독립 확인 대기", True
        except Exception as _e:
            if any(r["단계"] in ("4", "7") and r.get("출처") != "단계 기본" for r in hit):
                상태, 이름표 = "확인 필요", "독립 확인을 걸지 못함"
                print(f"  ⚠️ 독립 확인을 걸지 못해 «확인 필요»로 두었습니다({type(_e).__name__}).", file=sys.stderr)
    for r in hit:
        r["상태"], r["이름표"], r["바뀐날"] = 상태, 이름표, date.today().isoformat()
    쓰기(rows)
    if 독립대기:
        print(f"  · {기능} / {세부} → 확인 필요 (독립 확인 대기) — 만든 AI가 아니라 따로 띄운 확인 담당 AI가 본 뒤에 완료가 됩니다.")
        print("    턴이 끝나면 확인 담당 AI를 띄우라는 안내가 갑니다.")
        _파일물음(기능, 세부)
        return
    if 상태 == "완료" and not 낮춤:
        lp = _file().with_name("ledger.tsv")
        if lp.exists():
            with open(lp, "a", encoding="utf-8") as f:
                f.write("\t".join([date.today().isoformat(), "세부확인", "", 이름표, "", "", f"{기능} › {세부}"]) + "\n")
    print(f"  · {기능} / {세부} → {상태}" + (f" ({이름표})" if 이름표 else ""))
    if 상태 == "완료" and not 낮춤:
        try:
            import open_items
            open_items.main(["닿는일", f"{기능} {세부} {이름표}", f"{기능} › {세부}", "설계표"])
        except (SystemExit, Exception):
            pass
        _파일물음(기능, 세부)
    if 낮춤:
        print(("  ⚠️ 「" + 준말 + "」은 직접 확인한 것이 아니라서" if 준말 else "  ⚠️ 무엇으로 확인했는지가 없어")
              + " 「완료」가 아니라 「확인 필요 · 확인 안 함」으로 적었습니다.\n"
              f"     확인했으면: 세부상태 {기능} {세부} 완료 \"<무엇으로 확인했나 — 예: 휴대폰에서 눌러 봄>\"")
    if 상태 == "확인 필요" and not re.match(r"(직접|사람 확인)", 이름표) \
            and (기능, 세부) not in 언제읽기():
        if re.search(r"대기|기다|승인|심사|답 오|답이 오", 이름표):
            print("  [모델] 바깥 답을 기다리는 칸이면 무엇을 기다리는지 적으십시오 — 단계를 붙잡지 않고 «추후 확인 사항»으로 갑니다:\n"
                  f"     ledger.sh 세부언제 \"{기능}\" \"{세부}\" \"<무엇이 오면 — 예: 애플 심사 결과가 오면>\"")
        elif re.search(r"계정|카드|서명|휴대폰|실기기|사업자|본인", 이름표):
            print("  [모델] 사용자만 할 수 있는 칸이면 이름표를 «직접 — 까닭»으로 적으십시오 — 단계를 붙잡지 않고 «직접 하실 일»로 갑니다.\n"
                  "     먼저 도구로 해 보고, 막혔을 때만 사람 몫으로 넘깁니다.")


def 설치전(기능, 세부, 근거):
    근거 = (근거 or "").strip()
    if not 근거:
        sys.exit("  ⛔ 근거가 필요합니다 — 어느 파일에 있나 · 어느 시험이 통과하나")
    rows = 읽기()
    hit = [r for r in rows if r["기능"] == 기능 and r["세부기능"] == 세부]
    if not hit:
        sys.exit(f"  ⛔ 설계표에 「{기능} / {세부}」 자리가 없습니다 — 먼저: ledger.sh 세부기능 4 \"{기능}\" \"{세부}\"")
    for r in hit:
        r["상태"], r["이름표"], r["출처"], r["바뀐날"] = "완료", "", "설치 전 · " + 근거.replace("\t", " "), date.today().isoformat()
    쓰기(rows)
    print(f"  · {기능} / {세부} → 완료 (설치 전에 만듦 — {근거})")


def 설치전확인(기능, 세부, 확인):
    rows = 읽기()
    hit = [r for r in rows if r["기능"] == 기능 and r["세부기능"] == 세부]
    if not hit or not all(str(r.get("출처", "")).startswith("설치 전") for r in hit):
        sys.exit(f"  ⛔ 「{기능} / {세부}」은 설치 전 작업으로 적힌 자리가 아닙니다 — 평소처럼 세부상태로 적으십시오")
    세부상태(기능, 세부, "완료", 확인)


def _연결따짐(기능):
    try:
        import dependencies as _dp
        return 기능 in _dp.연결된기능(_file().with_name("ledger.tsv"))
    except Exception:
        return None


def _출처있는표준수(기능):
    try:
        import standards as _st
        d = _st.compute(_file().with_name("ledger.tsv"))
    except Exception:
        return None
    if d.get("못쟀다"):
        return 0
    return sum(1 for x in d.get("기능별", {}).get(기능, []) if _st.완성(x))


def _설명파일():
    return _file().with_name("plan-notes.tsv")


def 설명읽기():
    p = _설명파일()
    out = {}
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            if l and not l.startswith("#") and "\t" in l:
                k, v = l.split("\t", 1)
                out[k] = v
    return out


def 기능설명(기능, 설명):
    if 기능 not in {r["기능"] for r in 읽기()}:
        sys.exit(f"  ⛔ 「{기능}」은 설계표에 없는 기능입니다")
    p = _설명파일()
    if not p.exists():
        p.write_text("# 기능 설명 — 기능 ⇥ 한 줄 (tools/plan.py 가 쓴다)\n", encoding="utf-8")
    with open(p, "a", encoding="utf-8") as f:
        f.write(f"{기능}\t{(설명 or '').strip()}\n")
    print(f"  · 「{기능}」 설명: {설명}")


def _언제파일():
    return _file().with_name("plan-when.tsv")


def 언제읽기():
    p = _언제파일(); out = {}
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            if l and not l.startswith("#"):
                c = (l.split("\t") + [""] * 5)[:5]
                out[(c[0], c[1])] = {"언제": c[2], "물음": c[3], "지금까지": c[4]}
    return out


def 세부언제(기능, 세부, 언제, 물음="", 지금까지=""):
    if (기능, 세부) not in {(r["기능"], r["세부기능"]) for r in 읽기()}:
        sys.exit(f"  ⛔ 설계표에 「{기능} / {세부}」 자리가 없습니다")
    if not (언제 or "").strip():
        sys.exit("  ⛔ «언제»가 비었습니다 — 무엇이 먼저 일어나야 확인되나요")
    p = _언제파일()
    if not p.exists():
        p.write_text("# 때가 되면 확인할 것 — 기능 ⇥ 세부 ⇥ 언제 ⇥ 물음 ⇥ 지금까지 (tools/plan.py 가 쓴다)\n", encoding="utf-8")
    with open(p, "a", encoding="utf-8") as f:
        f.write("\t".join([기능, 세부, 언제.strip(), (물음 or "").strip(), (지금까지 or "").strip()]) + "\n")
    print(f"  · 「{기능} / {세부}」 — 나중에 확인할 것: {언제}")


def _화면파일():
    return _file().with_name("screens.tsv")


def 화면읽기():
    p = _화면파일()
    if not p.exists():
        return []
    화면, 순 = {}, []
    for l in p.read_text(encoding="utf-8").splitlines():
        if not l or l.startswith("#"):
            continue
        c = (l.split("\t") + [""] * 5)[:5]
        if c[0] == "화면" and c[1] and c[1] not in 화면:
            화면[c[1]] = {"이름": c[1], "설명": c[2], "요소": [], "이동": [], "종류": "",
                          "풀이름": "", "언제": "", "하는일": "", "상태": [], "갈림": "", "문제": []}
            순.append(c[1])
        elif c[0] == "요소" and c[1] in 화면:
            같은 = [e for e in 화면[c[1]]["요소"] if e["설명"] == c[2]]
            if 같은:
                같은[0]["기능"], 같은[0]["세부기능"] = c[3], c[4]
            else:
                화면[c[1]]["요소"].append({"번호": len(화면[c[1]]["요소"]) + 1, "설명": c[2], "기능": c[3], "세부기능": c[4]})
        elif c[0] == "요소빼기" and c[1] in 화면:
            화면[c[1]]["요소"] = [e for e in 화면[c[1]]["요소"] if e["설명"] != c[2]]
            for i, e in enumerate(화면[c[1]]["요소"]):
                e["번호"] = i + 1
        elif c[0] == "그림" and c[1] in 화면:
            for e in 화면[c[1]]["요소"]:
                if str(e["번호"]) == c[2]:
                    if c[3] == "비움":
                        e["그림"] = []
                    else:
                        e.setdefault("그림", []).append({"꼴": c[3], "문구": c[4]})
        elif c[0] == "종류" and c[1] in 화면:
            화면[c[1]]["종류"] = c[2]
        elif c[0] == "이동" and c[1] in 화면:
            같은 = [m for m in 화면[c[1]]["이동"] if m["다음"] == c[2]]
            if 같은:
                같은[0]["조건"] = c[3]
            else:
                화면[c[1]]["이동"].append({"다음": c[2], "조건": c[3]})
        elif c[0] == "갈림" and c[1] in 화면:
            화면[c[1]]["갈림"] = c[2]
        elif c[0] in ("이름", "언제", "하는일") and c[1] in 화면:
            화면[c[1]]["풀이름" if c[0] == "이름" else c[0]] = c[2]
        elif c[0] == "상태" and c[1] in 화면:
            화면[c[1]]["상태"].append({"상태": c[2], "때": c[3], "나쁨": c[4] == "나쁨"})
        elif c[0] == "상태비움" and c[1] in 화면:
            화면[c[1]]["상태"] = []
        elif c[0] == "문제" and c[1] in 화면 and c[2] and c[2] not in 화면[c[1]]["문제"]:
            화면[c[1]]["문제"].append(c[2])
        elif c[0] == "화면빼기" and c[1] in 화면:
            del 화면[c[1]]; 순.remove(c[1])
            for x in 화면.values():
                x["이동"] = [m for m in x["이동"] if m["다음"] != c[1]]
    return [화면[k] for k in 순]


def 없앤것읽기():
    p = _화면파일()
    out = []
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            c = (l.split("\t") + [""] * 3)[:3]
            if c[0] in ("기능빼기", "화면빼기") and c[1]:
                out.append({"종류": "기능" if c[0] == "기능빼기" else "화면", "이름": c[1], "왜": c[2]})
    return out


def 기능빼기(기능, 왜):
    rows = 읽기()
    남 = [r for r in rows if r["기능"] != 기능]
    if len(남) == len(rows):
        sys.exit(f"  ⛔ 설계표에 「{기능}」 기능이 없습니다")
    if len((왜 or "").strip()) < 4:
        sys.exit("  ⛔ 왜 빼는지 한 줄 적어 주십시오 — 없앤 기능인지, 다른 기능에 합쳤는지")
    단 = sorted({r["단계"] for r in rows if r["기능"] == 기능})
    쓰기(남)
    _딸린줄치우기(기능)
    _화면적기(["기능빼기", 기능, 왜.strip()])
    print(f"  · «{기능}» 기능을 뺐습니다 — {왜.strip()}  (설계표 {', '.join(단)}단계에서 {len(rows) - len(남)}줄 · 그 기능을 가리키던 화면 요소 · 엮임 · 상태 그림에서도 빠집니다)")


def 화면일읽기():
    p = _화면파일()
    if not p.exists():
        return []
    일, 순 = {}, []
    for l in p.read_text(encoding="utf-8").splitlines():
        c = (l.split("\t") + [""] * 4)[:4]
        if c[0] == "일" and c[1]:
            if c[1] not in 일:
                순.append(c[1])
            일[c[1]] = {"이름": c[1], "때": c[2], "차례": [s.split("|") for s in c[3].split(",") if s]}
        elif c[0] == "일빼기" and c[1] in 일:
            del 일[c[1]]; 순.remove(c[1])
        elif c[0] == "화면빼기" and c[1]:
            for k in 일:
                일[k]["차례"] = [g for g in ([n for n in s if n != c[1]] for s in 일[k]["차례"]) if g]
    return [일[k] for k in 순]


def 화면일(이름, 때, 차례):
    이름 = _이름(이름, "하는 일")
    names = {x["이름"] for x in 화면읽기()}
    if not 차례:
        sys.exit("  ⛔ 화면을 하나 이상 주십시오 — 이 일을 할 때 지나는 화면 차례")
    for s in 차례:
        for n in s.split("|"):
            if n not in names:
                sys.exit(f"  ⛔ 「{n}」 화면이 없습니다 — 먼저: plan.py 화면 \"{n}\" \"<설명>\"")
    _화면적기(["일", 이름, (때 or "").strip(), ",".join(차례)])
    print(f"  · 하는 일 «{이름}» — " + " → ".join(" 또는 ".join(s.split("|")) for s in 차례))


def _화면적기(줄):
    p = _화면파일()
    if not p.exists():
        p.write_text("# 화면 설계서 — 화면 ⇥ 이름 ⇥ 설명 | 요소 ⇥ 화면 ⇥ 설명 ⇥ 기능 | 이동 ⇥ 화면 ⇥ 다음 화면 ⇥ 무엇을 하면 (tools/plan.py 가 쓴다)\n", encoding="utf-8")
    with open(p, "a", encoding="utf-8") as f:
        f.write("\t".join(줄) + "\n")


def 화면(이름, 설명):
    이름 = _이름(이름, "화면")
    if any(x["이름"] == 이름 for x in 화면읽기()):
        sys.exit(f"  ⛔ 「{이름}」 화면이 이미 있습니다")
    _화면적기(["화면", 이름, (설명 or "").strip()])
    c = ord(이름[-1]); 을 = "을" if 0xAC00 <= c <= 0xD7A3 and (c - 0xAC00) % 28 else "를"
    print(f"  · 화면 «{이름}»{을} 더했습니다")


def 화면요소(이름, 설명, 기능, 세부=""):
    if not any(x["이름"] == 이름 for x in 화면읽기()):
        sys.exit(f"  ⛔ 「{이름}」 화면이 없습니다 — 먼저: plan.py 화면 \"{이름}\" \"<설명>\"")
    if 기능 not in {r["기능"] for r in 읽기()}:
        sys.exit(f"  ⛔ 「{기능}」은 설계표에 없는 기능입니다 — 화면 위 요소는 설계표의 기능과 이어져야 진행 상태가 보입니다")
    if 세부 and 세부 not in {r["세부기능"] for r in 읽기() if r["기능"] == 기능}:
        sys.exit(f"  ⛔ 「{기능}」에 「{세부}」 세부기능이 없습니다")
    _화면적기(["요소", 이름, (설명 or "").strip(), 기능, 세부 or ""])
    print(f"  · «{이름}» 화면에 요소를 더했습니다 — {설명} ({기능}{' › ' + 세부 if 세부 else ''})")


def 화면그림(이름, 번호, 꼴, 문구=""):
    꼴들 = ("글", "제목", "버튼", "입력", "목록", "사진", "그래프", "숫자판", "탭", "비움")
    if 꼴 not in 꼴들:
        sys.exit("  ⛔ 꼴은 " + " · ".join(꼴들) + " 중 하나입니다")
    g = next((x for x in 화면읽기() if x["이름"] == 이름), None)
    if not g:
        sys.exit(f"  ⛔ 「{이름}」 화면이 없습니다")
    if not any(str(e["번호"]) == str(번호) for e in g["요소"]):
        sys.exit(f"  ⛔ 「{이름}」 화면에 {번호}번 요소가 없습니다")
    _화면적기(["그림", 이름, str(번호), 꼴, (문구 or "").strip()])
    print(f"  · «{이름}» {번호}번 그림 — {꼴}: {문구}")


def 화면종류(이름, 종류):
    if 종류 not in ("폰", "모니터", "메일"):
        sys.exit("  ⛔ 화면 종류는 «폰» · «모니터» · «메일»입니다")
    if not any(x["이름"] == 이름 for x in 화면읽기()):
        sys.exit(f"  ⛔ 「{이름}」 화면이 없습니다")
    _화면적기(["종류", 이름, 종류])
    print(f"  · «{이름}» → {종류} 화면")


def 화면이동(이름, 다음, 조건):
    names = {x["이름"] for x in 화면읽기()}
    for n in (이름, 다음):
        if n not in names:
            sys.exit(f"  ⛔ 「{n}」 화면이 없습니다")
    _화면적기(["이동", 이름, 다음, (조건 or "").strip()])
    print(f"  · «{이름}» → «{다음}» ({조건})")


def 화면칸(이름, 칸, 글):
    if not any(x["이름"] == 이름 for x in 화면읽기()):
        sys.exit(f"  ⛔ 「{이름}」 화면이 없습니다")
    글 = (글 or "").strip()
    if not 글:
        sys.exit("  ⛔ 빈 글은 적지 않습니다")
    _화면적기([칸, 이름, 글])
    print(f"  · «{이름}» {dict(이름='풀어 쓴 이름', 언제='언제 보나', 하는일='하는 일', 갈림='갈림 물음')[칸]} — {글}")


def 화면상태(이름, 상태, 때="", 나쁨=""):
    if not any(x["이름"] == 이름 for x in 화면읽기()):
        sys.exit(f"  ⛔ 「{이름}」 화면이 없습니다")
    if 나쁨 not in ("", "나쁨"):
        sys.exit("  ⛔ 넷째 칸은 비우거나 «나쁨»입니다(실패 · 만료처럼 끝나는 상태)")
    _화면적기(["상태", 이름, 상태.strip(), (때 or "").strip(), 나쁨])
    print(f"  · «{이름}» 상태 «{상태}»" + (f" → {때}" if 때 else ""))


def _기록낮춤():
    p = _file().with_name("ledger.tsv")
    out = {}
    if not p.exists():
        return out
    _정함 = {(r["기능"], r["세부기능"]) for r in 읽기() if r["단계"] in ("1", "3")}
    for l in p.read_text(encoding="utf-8").splitlines():
        c = l.split("\t")
        if len(c) < 7 or c[1] not in ("됐다", "세부확인", "독립확인") or not c[6].strip():
            continue
        if c[1] == "독립확인":
            out[tuple(c[6].split(" › ", 1))] = None
            continue
        if c[1] == "세부확인" and tuple(c[6].split(" › ", 1)) in _정함:
            for x in c[6].split(" · "):
                if " › " in x:
                    out[tuple(x.split(" › ", 1))] = None
            continue
        안함 = any(t in c[3].replace(" ", "") for t in 미확인말)
        for x in c[6].split(" · "):
            if " › " in x:
                out[tuple(x.split(" › ", 1))] = c[0] if 안함 else None
    return {k: v for k, v in out.items() if v}


소개칸 = (("한줄", "한 줄 소개"), ("누구", "대상 고객"), ("문제", "해결할 문제"), ("대안", "현재 대안"), ("왜지금", "왜 지금인가"),
         ("해결", "해결 방법"), ("뺄것", "첫 버전 제외 범위"), ("성공기준", "성공 기준"), ("첫사용자", "초기 사용자 확보 채널"), ("수익", "수익 모델"))
소개필수 = ("한줄", "누구", "문제")


def _기획채움(rows):
    if any(str(r["단계"]).strip() == "1" for r in rows):
        return []
    lp = _file().with_name("ledger.tsv")
    소개, 설정, 정책 = {}, {}, {}
    try:
        for l in lp.read_text(encoding="utf-8", errors="replace").splitlines():
            c = l.split("\t")
            if len(c) > 3 and c[2].strip() and c[3].strip():
                칸 = {"제품소개": 소개, "앱설정": 설정, "실패정책": 정책}.get(c[1])
                if 칸 is not None:
                    칸[c[2]] = (c[3].strip(), c[0][:10])
    except OSError:
        return []
    if not 소개:
        return []

    def 줄(묶음, 이름, 답):
        return {"단계": "1", "기능": 묶음, "세부기능": 이름, "상태": "완료" if 답 else "시작 전",
                "이름표": 답[0] if 답 else "", "출처": "기획 기록", "바뀐날": 답[1] if 답 else ""}
    out = [줄("제품 소개", 이름, 소개.get(k)) for k, 이름 in 소개칸 if k in 소개 or k in 소개필수]
    try:
        import stage_end as _se
        out += [줄("앱 설정", 이름, 설정.get(k)) for k, 이름 in _se.앱설정칸.items()]
    except Exception:
        pass
    try:
        import failure_plan as _fp
        out += [줄("실패 정책", x["질문"], 정책.get(x["번호"])) for x in _fp.해당정책(lp)]
    except Exception:
        pass
    return out


def _맞춘날(rows) -> str:
    def 날(것):
        return max((r.get("바뀐날") or "" for r in 것 if not (r.get("출처") == "단계 기본" and r["상태"] == "시작 전")), default="")
    return 날([r for r in rows if str(r["단계"]) in ("4", "5", "6", "7", "8")]) or 날(rows)


def compute():
    rows = 읽기()
    _설명 = 설명읽기()
    try:
        import acceptance as _ac
        _기준, _열 = _ac.기준표(), _ac.열린것()
    except Exception:
        _기준, _열 = {}, []
    _언제 = 언제읽기()
    낮출 = _기록낮춤()
    for r in rows:
        d = 낮출.get((r["기능"], r["세부기능"]))
        if d and r["상태"] == "완료" and (r.get("바뀐날") or "") <= d:
            r["상태"], r["이름표"] = "확인 필요", "확인 안 함"
    per = {}
    for r in rows + _기획채움(rows):
        st = per.setdefault(r["단계"], {"기능들": [], "_i": {}})
        if r["기능"] not in st["_i"]:
            st["_i"][r["기능"]] = len(st["기능들"])
            st["기능들"].append({"기능": r["기능"], "세부": [], "수": {k: 0 for k in 상태들}, "설명": _설명.get(r["기능"], "")})
        f = st["기능들"][st["_i"][r["기능"]]]
        완 = r["상태"] == "완료"
        f["세부"].append({"이름": r["세부기능"], "상태": r["상태"], "이름표": "" if 완 else r["이름표"],
                         "확인": r["이름표"] if 완 else "", "출처": r["출처"], "바뀐날": r.get("바뀐날") or "",
                         "때": (_언제.get((r["기능"], r["세부기능"])) if not 완 else None),
                         "기준": (_기준.get((r["기능"], r["세부기능"])) or {}).get("기준", ""),
                         "기준확인": (_기준.get((r["기능"], r["세부기능"])) or {}).get("확인", "")})
        f["수"][r["상태"]] = f["수"].get(r["상태"], 0) + 1
    for st in per.values():
        st.pop("_i")
        st["세부전체"] = sum(len(f["세부"]) - f["수"]["넘어감"] for f in st["기능들"])
        st["세부넘어감"] = sum(f["수"]["넘어감"] for f in st["기능들"])
        st["세부완료"] = sum(f["수"]["완료"] for f in st["기능들"])
        st["세부추후"] = sum(1 for f in st["기능들"] for z in f["세부"] if 추후인가(z["상태"], z.get("이름표"), bool(z.get("때"))))
        st["세부직접"] = sum(1 for f in st["기능들"] for z in f["세부"]
                         if not 추후인가(z["상태"], z.get("이름표"), bool(z.get("때"))) and 직접인가(z["상태"], z.get("이름표")))
    있는 = {}
    for r in rows:
        있는.setdefault(r["기능"], set()).add(r["세부기능"])
    화면 = 화면읽기()
    for x in 화면:
        새 = []
        for e in x["요소"]:
            if e["기능"] and 있는 and e["기능"] not in 있는:
                continue
            if e["세부기능"] and e["세부기능"] not in 있는.get(e["기능"], set()):
                e = dict(e, 세부기능="")
            새.append(e)
        for i, e in enumerate(새, 1):
            e["번호"] = i
        x["요소"] = 새
    return {"있나": bool(rows), "맞춘날": _맞춘날(rows), "상태들": 상태들, "단계": per, "화면들": 화면, "하는일들": 화면일읽기(), "없앤것": 없앤것읽기(),
            "안정함": [{"번호": v["번호"], "무엇": v["무엇"], "추측": v["추측"]} for v in _열]}


def 보기():
    d = compute()
    if not d["있나"]:
        print("  설계표가 비었습니다 — 설계 단계에서 기능과 세부기능 자리를 만듭니다.")
        return
    표 = {"시작 전": "○", "진행 중": "◐", "완료": "✓", "확인 필요": "!", "방법 찾는 중": "×", "넘어감": "–"}
    for k in sorted(d["단계"], key=int):
        st = d["단계"][k]
        print(f"\n  [{단계이름[int(k)]}] 세부기능 {st['세부완료']}/{st['세부전체']} 완료")
        for f in st["기능들"]:
            n = len(f["세부"])
            print(f"    {f['기능']}  {f['수']['완료']}/{n}")
            for s in f["세부"]:
                print(f"      {표.get(s['상태'], '?')} {s['이름']} — {s['상태']}"
                      + (f" ({s['이름표']})" if s["이름표"] else ""))


if __name__ == "__main__":
    잠그기()
    a = sys.argv[1:]
    if "--개발이유" in a:
        i = a.index("--개발이유")
        _개발이유 = (a[i + 1] if i + 1 < len(a) else "").strip()
        if not _개발이유:
            sys.exit("  ⛔ --개발이유 뒤에 까닭을 적어 주십시오")
        a = a[:i] + a[i + 2:]
    cmd = a[0] if a else "보기"
    try:
        if cmd == "기능추가" and len(a) >= 3:
            기능추가(a[1], a[2], a[3:])
        elif cmd == "단계기본" and len(a) == 2:
            단계기본깔기(a[1])
        elif cmd == "단계확인잇기" and len(a) == 4:
            단계확인잇기(a[1], a[2], a[3])
        elif cmd == "세부기능" and len(a) == 4:
            세부기능(a[1], a[2], a[3])
        elif cmd == "세부옮김" and len(a) in (4, 5):
            세부옮김(a[1], a[2], a[3], a[4] if len(a) > 4 else "")
        elif cmd == "세부빼기" and len(a) == 3:
            세부빼기(a[1], a[2])
        elif cmd == "세부이름" and len(a) == 4:
            세부이름(a[1], a[2], a[3])
        elif cmd == "조종석표시" and len(a) == 4:
            조종석표시(a[1], a[2], a[3])
        elif cmd == "검증짝닫기" and len(a) == 3:
            검증짝닫기(a[1], a[2])
        elif cmd == "세부상태" and len(a) in (4, 5):
            세부상태(a[1], a[2], a[3], a[4] if len(a) == 5 else "")
        elif cmd == "설치전" and len(a) == 4:
            설치전(a[1], a[2], a[3])
        elif cmd == "설치전확인" and len(a) == 4:
            설치전확인(a[1], a[2], a[3])
        elif cmd == "화면" and len(a) == 3:
            화면(a[1], a[2])
        elif cmd == "화면그림" and len(a) in (4, 5):
            화면그림(a[1], a[2], a[3], a[4] if len(a) == 5 else "")
        elif cmd == "화면요소" and len(a) in (4, 5):
            화면요소(a[1], a[2], a[3], a[4] if len(a) == 5 else "")
        elif cmd == "세부언제" and 4 <= len(a) <= 6:
            세부언제(a[1], a[2], a[3], a[4] if len(a) > 4 else "", a[5] if len(a) > 5 else "")
        elif cmd == "기능설명" and len(a) == 3:
            기능설명(a[1], a[2])
        elif cmd == "화면종류" and len(a) == 3:
            화면종류(a[1], a[2])
        elif cmd == "화면이동" and len(a) == 4:
            화면이동(a[1], a[2], a[3])
        elif cmd in ("화면이름", "화면언제", "화면하는일", "화면갈림") and len(a) == 3:
            화면칸(a[1], cmd[2:], a[2])
        elif cmd == "화면상태" and 3 <= len(a) <= 5:
            화면상태(a[1], a[2], a[3] if len(a) > 3 else "", a[4] if len(a) > 4 else "")
        elif cmd == "화면일" and len(a) >= 4:
            화면일(a[1], a[2], a[3:])
        elif cmd == "화면문제" and len(a) == 3:
            if a[1] not in {x["이름"] for x in 화면읽기()}:
                sys.exit(f"  ⛔ 「{a[1]}」 화면이 없습니다")
            if len(a[2].strip()) < 6:
                sys.exit("  ⛔ 문제 글은 «지금 하실 일»에 뜨는 글의 앞부분을 6글자 넘게 적어 주십시오")
            _화면적기(["문제", a[1], a[2].strip()])
            print(f"  · «{a[1]}» 화면의 문제 — {a[2].strip()}")
        elif cmd == "기능빼기" and len(a) == 3:
            기능빼기(a[1], a[2])
        elif cmd == "화면빼기" and len(a) == 3:
            if a[1] not in {x["이름"] for x in 화면읽기()}:
                sys.exit(f"  ⛔ 「{a[1]}」 화면이 없습니다")
            if len(a[2].strip()) < 4:
                sys.exit("  ⛔ 왜 빼는지 한 줄 적어 주십시오 — 없앤 화면인지, 잘못 적은 화면인지")
            _화면적기(["화면빼기", a[1], a[2].strip()])
            print(f"  · «{a[1]}» 화면을 뺐습니다 — {a[2].strip()} (그 화면으로 가던 이동과 하는 일의 차례에서도 뺐습니다)")
        elif cmd == "화면일빼기" and len(a) == 2:
            if a[1] not in {x["이름"] for x in 화면일읽기()}:
                sys.exit(f"  ⛔ 「{a[1]}」 하는 일이 없습니다")
            _화면적기(["일빼기", a[1]])
            print(f"  · 하는 일 «{a[1]}»을 뺐습니다")
        elif cmd == "화면요소빼기" and len(a) == 3:
            g = next((x for x in 화면읽기() if x["이름"] == a[1]), None)
            if not g:
                sys.exit(f"  ⛔ 「{a[1]}」 화면이 없습니다")
            if not any(e["설명"] == a[2] for e in g["요소"]):
                sys.exit(f"  ⛔ 「{a[1]}」 화면에 «{a[2]}» 요소가 없습니다")
            _화면적기(["요소빼기", a[1], a[2]])
            print(f"  · «{a[1]}» 화면에서 요소를 뺐습니다 — {a[2]}")
        elif cmd == "화면상태비움" and len(a) == 2:
            _화면적기(["상태비움", a[1]])
        elif cmd == "보기":
            보기()
        elif cmd == "json":
            print(json.dumps(compute(), ensure_ascii=False))
        else:
            sys.exit(__doc__.split("쓰는 법:")[1])
    except BrokenPipeError:
        pass
