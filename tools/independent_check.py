#!/usr/bin/env python3
"""독립 확인 — 코딩한 AI가 아니라 따로 띄운 확인 에이전트가 «정말 되나»를 본다.

에이전트가 점검해 정상인 것이다. 만든 AI의 시험 통과는 확인이 아니고, 사용자가 직접 써 보는 것은 «테스트»다. 실패하면 알리기만 하고 막지 않는다. 이미 완료된 것은 새 판 첫 대화에서 한 번 확인한다.
왜: 완료를 정하는 것이 코딩한 AI 자신이면, 시험은 통과하는데 실제로는 안 되는 기능을 놓친다.

흐름:
  ① 개발 · 수정 단계 세부기능을 «완료»로 적으면 plan.py 가 «확인 필요 · 독립 확인 대기»로 적고
     여기 «대기» 줄을 남긴다. 이미 완료였던 것은 처음 한 번(소급) «대기» 줄만 남기고 완료는 그대로 둔다.
  ② 턴 끝(check_touched.sh)이 이 파일을 인자 없이 부른다 — 대기가 있으면 확인 에이전트를 띄우라고 모델에게 알린다.
  ③ 모델은 «설명» 이 만든 파일 경로 하나만 에이전트에게 준다. 설명은 기록(정한 것 · 표준 · 실패 경우)에서 짓는다 —
     코딩한 AI의 «다 됐다»는 판단은 넣지 않는다.
  ④ 에이전트가 결과 파일을 남기고 «기록» 으로 판정을 적는다 — 통과 · 사람이면 완료, 실패면 «확인 필요»(막지 않는다).
     실거래 결제 · 눈으로 보는 화면 · 운영에서 일부러 닫아 둔 것)은 판정에 넣지 않고 테스트 단계의 남은 것으로 넘긴다.
⚠️ 한계: 코딩한 AI가 결과 파일을 직접 써서 «기록»을 부르는 것은 완전히 막지 못한다 — 설명에만 있는 열쇠를 요구해 어렵게 할 뿐이다.

사용:  independent_check.py                         대기가 있으면 모델 안내를 찍고 끝값 1(턴 끝 검사)
       independent_check.py 목록
       independent_check.py 설명 <기능> <세부기능>    확인 에이전트에게 줄 설명 파일을 짓고 경로를 찍는다
       independent_check.py 기록 <기능> <세부기능> 통과|실패|사람 "<근거 한 줄>" <결과 파일>
       independent_check.py 근거없음                            어느 코드인지 안 적힌 완료를 모두 보인다
       independent_check.py 바뀜                                완료한 뒤 코드가 바뀐 기능을 모두 보인다
       independent_check.py 파일 <기능> <세부기능> <파일…>        그 기능을 만드는 코드 파일을 잇는다 (코드에 없는 일이면: 없음 "<까닭>")
       independent_check.py 다시 <기능> <세부기능>               완료한 뒤 동작이 바뀌었으면 다시 확인하게 한다
       independent_check.py 그대로 <기능> <세부기능> "<본 것>"   코드는 바뀌었지만 동작은 그대로다
       independent_check.py 중요 <기능> | 중요뺌 <기능>   사람이 «이것도 중요해» · «이건 아니야»라고 한 것
"""
import hashlib
import os
import re
import secrets
import sys
from datetime import date, timedelta
from pathlib import Path

여기 = Path(__file__).resolve().parent
sys.path.insert(0, str(여기))
sys.path.insert(0, str(여기.parent / "bin"))
import plan
from important import 분야

판정말 = {"통과": ("완료", "독립 확인: "), "실패": ("확인 필요", "독립 확인 실패"), "사람": ("완료", "독립 확인: ")}
사람항목머리 = "## 사람이 볼 항목"
테스트단계 = "5. 테스트"
대상단계 = {"4", "7"}


def _상태폴더() -> Path:
    return plan._file().parent


def _기록() -> Path:
    return _상태폴더() / "ledger.tsv"


def _파일() -> Path:
    return _상태폴더() / "internal" / "independent_checks.tsv"


def 읽기() -> dict:
    out = {}
    p = _파일()
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            if not l or l.startswith("#"):
                continue
            c = (l.split("\t") + [""] * 7)[:7]
            out[(c[1], c[2])] = {"날": c[0], "기능": c[1], "세부": c[2], "상태": c[3], "근거": c[4], "열쇠": c[5], "확인말": c[6]}
    return out


def _적기(기능, 세부, 상태, 근거="", 열쇠="", 확인말="", 날=""):
    p = _파일()
    p.parent.mkdir(parents=True, exist_ok=True)
    새 = not p.exists()
    with open(p, "a", encoding="utf-8") as f:
        if 새:
            f.write("# 독립 확인 — 날 ⇥ 기능 ⇥ 세부기능 ⇥ 대기|통과|실패|사람 ⇥ 근거 ⇥ 열쇠 ⇥ 코딩한 AI가 적은 확인 (tools/independent_check.py 가 쓴다)\n")
        f.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in
                          (날 or date.today().isoformat(), 기능, 세부, 상태, 근거, 열쇠, 확인말)) + "\n")


def 중요한가(기능) -> bool:
    return bool(분야(기능, str(_기록())))


def 대상인가(기능, 세부) -> bool:
    단 = {r["단계"] for r in plan.읽기() if r["기능"] == 기능 and r["세부기능"] == 세부 and r.get("출처") != "단계 기본"}
    return bool(단 & 대상단계)


def 대기적기(기능, 세부, 확인말=""):
    _적기(기능, 세부, "대기", "", "", 확인말)


def 소급():
    표 = _상태폴더() / "internal" / "independent_retro.done"
    if not plan._file().exists():
        return 0
    있음, n = 읽기(), 0
    for r in plan.읽기():
        if r["단계"] in 대상단계 and r["상태"] == "완료" and (r["기능"], r["세부기능"]) not in 있음 and 중요한가(r["기능"]):
            대기적기(r["기능"], r["세부기능"], r["이름표"]); n += 1
    표.parent.mkdir(parents=True, exist_ok=True)
    표.write_text(date.today().isoformat() + f"\t{n}\n", encoding="utf-8")
    return n


def 대기목록():
    return [v for v in 읽기().values() if v["상태"] == "대기"]


def _근거파일(글, 파일들, 앞="") -> set:
    나온 = set()
    for w in re.findall(r"[\w가-힣@./\-\[\]()]+\.[A-Za-z]{1,6}", 글 or ""):
        w = w.strip("()").removeprefix("./")
        칸 = w.lower().split("/")
        w = w if w in 파일들 else 앞 + w
        if w in 파일들 and not w.lower().endswith((".md", ".txt", ".tsv", ".csv", ".log", ".toml", ".json", ".lock", ".yml")) \
           and not any(x.startswith(("test", "docs")) or x.endswith("tests") for x in 칸) and ".test." not in w and ".spec." not in w:
            나온.add(w)
    return 나온


def _연결파일() -> Path:
    return _상태폴더() / "internal" / "feature_files.tsv"


def 연결() -> dict:
    try:
        줄들 = _연결파일().read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return {}
    return {(c[1], c[2]): [x for x in c[3].split("|") if x] for c in ((l.split("\t") + [""] * 5) for l in 줄들) if c[0] and not c[0].startswith("#")}


def 이름옮김(기능, 옛, 새):
    v = 읽기().get((기능, 옛))
    if v:
        _적기(기능, 새, v["상태"], v["근거"], v["열쇠"], v["확인말"], v["날"])
    이은 = 연결().get((기능, 옛))
    if 이은 is not None:
        with open(_연결파일(), "a", encoding="utf-8") as f:
            f.write("\t".join((date.today().isoformat(), 기능, 새, "|".join(이은), "이름을 바꿈")) + "\n")


def _저장소():
    from lint_done_unclosed import git
    repo = git(_상태폴더(), "rev-parse", "--show-toplevel").strip()
    if not repo:
        return None
    앞 = os.path.relpath(_상태폴더().resolve().parent, Path(repo).resolve()).replace(os.sep, "/")
    return Path(repo), "" if 앞 == "." else 앞 + "/", {x for x in git(Path(repo), "-c", "core.quotepath=off", "ls-files").splitlines() if x}


def _완료와근거(곳, 이것=None) -> list:
    _, 앞, 파일들 = 곳
    본, 이은, 말 = 읽기(), 연결(), {}
    try:
        for l in _기록().read_text(encoding="utf-8", errors="replace").splitlines():
            c = l.split("\t")
            if len(c) > 6 and c[1] in ("됐다", "세부확인", "독립확인") and c[6]:
                말[c[6]] = 말.get(c[6], "") + " " + c[2] + " " + c[3]
    except OSError:
        pass
    나온 = []
    for r in plan.읽기():
        k = (r["기능"], r["세부기능"])
        if r["단계"] not in 대상단계 or r.get("출처") == "단계 기본" or (k != 이것 if 이것 else r["상태"] != "완료"):
            continue
        v = 본.get(k) or {}
        if v.get("상태") == "대기" and not 이것:
            continue
        if k in 이은:
            것 = set(이은[k])
        else:
            것 = _근거파일(" ".join((r["이름표"], r.get("출처") or "", v.get("확인말") or "", v.get("근거") or "", 말.get(f"{k[0]} › {k[1]}", ""))), 파일들, 앞)
            if not 것:
                이름 = hashlib.sha1(f"{k[0]}\t{k[1]}".encode("utf-8")).hexdigest()[:10]
                try:
                    것 = _근거파일((_상태폴더() / "internal" / "checks" / f"{이름}.result.md").read_text(encoding="utf-8", errors="replace"), 파일들, 앞)
                except OSError:
                    pass
            것 = 것 or None
        나온.append((*k, max(r.get("바뀐날") or "", v.get("날") or ""), 것))
    return 나온


def 근거없는완료() -> list:
    곳 = _저장소()
    return [(a, b) for a, b, _, 것 in _완료와근거(곳) if 것 is None] if 곳 and 곳[2] else []


def 파일물음(기능, 세부):
    곳 = _저장소()
    if 곳 and 곳[2] and any(x[3] is None for x in _완료와근거(곳, (기능, 세부))):
        print(f"  [모델] 이 기능을 만드는 코드 파일을 적으십시오: ledger.sh 독립확인 파일 \"{기능}\" \"{세부}\" <파일 경로…> — 코드에 없는 일이면 파일 대신 없음 \"<까닭>\"")


def 바뀐완료() -> list:
    from lint_done_unclosed import git
    곳 = _저장소()
    본, 쉬는날 = 읽기(), (date.today() - timedelta(days=7)).isoformat()
    후보 = [x for x in _완료와근거(곳) if x[2] and x[3] and (본.get(x[:2]) or {}).get("날", "") < 쉬는날] if 곳 else []
    if not 후보:
        return []
    바뀜, 날 = {}, ""
    for l in git(곳[0], "-c", "core.quotepath=off", "log", "--format=@%cs", "--name-only", "--since=" + min(x[2] for x in 후보)).splitlines():
        if l.startswith("@"):
            날 = l[1:]
        elif l:
            바뀜.setdefault(l, 날)
    나온 = []
    for 기능, 세부, 적은날, 것 in 후보:
        뒤 = sorted(f for f in 것 if 바뀜.get(f, "") > 적은날)
        if 뒤:
            나온.append((기능, 세부, 뒤[0]))
    return sorted(나온, key=lambda x: x[2])


def 파일연결(기능, 세부, 것들):
    if not any(r["기능"] == 기능 and r["세부기능"] == 세부 for r in plan.읽기()):
        sys.exit(f"  ⛔ 설계표에 「{기능} / {세부}」 자리가 없습니다")
    까닭, 담음 = "", []
    if 것들[0] == "없음":
        까닭 = " ".join(것들[1:]).strip()
        if not 까닭:
            sys.exit("  ⛔ 코드에 없는 일이면 까닭이 필요합니다 — 예: 없음 \"콘솔에서 설정함\"")
    else:
        곳 = _저장소()
        if not 곳:
            sys.exit("  ⛔ 이 폴더는 git 으로 관리하지 않아 코드가 바뀐 날을 알 수 없습니다")
        맨위 = 곳[0].resolve()
        for x in 것들:
            길 = next((p for p in (맨위 / (곳[1] + x), 맨위 / x) if p.is_file()), None)
            if 길 is None or 맨위 not in 길.resolve().parents:
                sys.exit(f"  ⛔ 제품에 「{x}」 파일이 없습니다 — 제품 폴더부터의 경로로 적으십시오")
            담음.append(os.path.relpath(길, 맨위).replace(os.sep, "/"))
    p = _연결파일()
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in (date.today().isoformat(), 기능, 세부, "|".join(담음), 까닭)) + "\n")
    print(f"  · 근거 파일을 적었습니다: {기능} / {세부}" + (f" — {' · '.join(담음)}" if 담음 else f" — 코드에 없는 일({까닭})"))


def 다시(기능, 세부):
    if not any(r["기능"] == 기능 and r["세부기능"] == 세부 for r in plan.읽기()) or not 대상인가(기능, 세부):
        sys.exit(f"  ⛔ 「{기능} / {세부}」은 개발 · 수정 단계의 세부기능이 아닙니다")
    대기적기(기능, 세부, (읽기().get((기능, 세부)) or {}).get("확인말", ""))
    print(f"  · 다시 확인할 것으로 적었습니다: {기능} / {세부}")


def 그대로(기능, 세부, 까닭):
    if not any(r["기능"] == 기능 and r["세부기능"] == 세부 and r["상태"] == "완료" for r in plan.읽기()):
        sys.exit(f"  ⛔ 「{기능} / {세부}」은 완료한 세부기능이 아닙니다")
    if not (까닭 or "").strip():
        sys.exit("  ⛔ 무엇을 보고 그대로라고 했는지 한 줄이 필요합니다")
    v = 읽기().get((기능, 세부)) or {}
    if v.get("상태") == "대기":
        sys.exit("  ⛔ 독립 확인을 기다리는 항목입니다 — 확인 결과로 닫으십시오")
    _적기(기능, 세부, v.get("상태") or "그대로", ((v.get("근거") or "") + " · 뒤의 변경은 동작과 무관: " + 까닭.strip()).strip(" ·"), v.get("열쇠") or "", v.get("확인말") or "")
    print(f"  · 완료를 그대로 둡니다: {기능} / {세부}")


def _기록줄(칸, 무엇):
    out = []
    try:
        for l in _기록().read_text(encoding="utf-8").splitlines():
            c = l.split("\t")
            if len(c) > 2 and c[1] == 칸 and 무엇 in l:
                out.append(c)
    except OSError:
        pass
    return out


def 설명(기능, 세부) -> Path:
    if (기능, 세부) not in 읽기():
        sys.exit(f"  ⛔ 「{기능} / {세부}」은 독립 확인 대기 항목이 아닙니다 — independent_check.py 목록 을 보십시오")
    v = 읽기()[(기능, 세부)]
    폴더 = _상태폴더() / "internal" / "checks"
    폴더.mkdir(parents=True, exist_ok=True)
    이름 = hashlib.sha1(f"{기능}\t{세부}".encode("utf-8")).hexdigest()[:10]
    결과 = 폴더 / f"{이름}.result.md"
    이미 = 폴더 / f"{이름}.brief.md"
    if v["상태"] == "대기" and v["열쇠"] and 이미.exists():
        return 이미
    열쇠 = secrets.token_hex(8)
    _적기(기능, 세부, "대기", "", 열쇠, v["확인말"])
    결과.unlink(missing_ok=True)
    기능설명 = plan.설명읽기().get(기능, "")
    표준 = [c for c in _기록줄("표준", 기능) if len(c) > 5 and c[5] == 기능]
    결정 = [c for c in _기록줄("결정", 기능)][-8:]
    ledger = Path(__file__).resolve().parent.parent / "bin" / "ledger.sh"
    글 = [f"# 독립 확인 — {기능} / {세부}", "",
          "당신은 이 기능을 만든 대화와 따로 떠 있는 확인 담당입니다. 만든 대화의 설명은 받지 않았습니다.",
          "이 파일과 제품 코드 · 기록만 보고, 이 세부기능이 실제로 되는지 확인하십시오.", "",
          "## 지키는 것",
          "- 제품 파일을 고치지 않습니다. 쓰는 파일은 아래 결과 파일 하나뿐입니다.",
          "- 빌드 · 시험 · 실행할 수 있는 것은 실제로 돌립니다. 코드를 읽기만 하고 «된다»고 하지 않습니다.",
          "- 스크린샷은 찍지 않습니다. 시뮬레이터 · 에뮬레이터는 같은 목적으로 두 번 실패하면 멈춥니다.",
          "- 판정은 코드로 확인할 수 있는 것(시험 · 빌드 · 실행 · 서버 응답)만으로 합니다.",
          f"- 사람만 볼 수 있는 것(실제 계정 로그인 · 실거래 결제 · 눈으로 보는 화면 · 운영에서 일부러 닫아 둔 것)은 판정에 넣지 않습니다. 결과 파일의 «{사람항목머리[3:]}» 아래에 적으면 테스트 단계로 넘어갑니다.",
          "- 돈이 실제로 나가는 결제 · 실제 계정 만들기 · 남에게 보내기는 하지 않습니다. 시험 환경이 있으면 그것만 씁니다.", "",
          "## 확인할 것", f"- 기능: {기능}", f"- 세부기능: {세부}"]
    if 기능설명:
        글.append(f"- 기능 설명(기록): {기능설명}")
    try:
        import acceptance as _ac
        _기 = _ac.기준(기능, 세부)
    except Exception:
        _기 = None
    if _기:
        글.append(f"- 합격 기준({'사용자 확인' if _기['확인'] == '확인됨' else 'AI 초안'}): {_기['기준']} — 이 기준대로 실제로 돌려 보고 판정하십시오")
    if 표준:
        글 += ["", "## 이 기능의 정한 방식과 실패 경우(기록) — 실패 경우마다 사용자가 무엇을 보는지 확인하십시오"]
        for c in 표준:
            글.append(f"- {c[2]}" + (f" · 도구: {c[7]}" if len(c) > 7 and c[7] else "") + (f" · 실패 경우: {c[8]}" if len(c) > 8 and c[8] else ""))
    if 결정:
        글 += ["", "## 이 기능에 걸린 정한 것(기록)"] + [f"- {c[2]}" for c in 결정]
    글 += ["", "## 끝나면 — 이 두 가지를 차례로 하십시오",
           f"1. 결과 파일을 씁니다: {결과}",
           f"   첫 줄에 `열쇠: {열쇠}` 를 적고, 그 아래에 돌린 명령 · 본 것 · 판정 까닭을 적습니다.",
           f"   사람이 볼 것이 있으면 `{사람항목머리}` 머리 아래에 한 줄씩 적습니다.",
           f"2. 판정을 적습니다(통과 · 실패 · 사람 중 하나):",
           f"   \"{ledger}\" 독립확인 기록 \"{기능}\" \"{세부}\" <통과|실패|사람> \"<근거 한 줄>\" \"{결과}\"",
           "", "판정 기준: 통과 = 코드로 확인할 수 있는 것을 실제로 돌려 모두 맞았다 · 실패 = 돌려서 틀린 것을 봤다 · 사람 = 코드로 확인할 수 있는 것이 하나도 없어 전부 사람이 봐야 한다.",
           "돌려 보지 못했으면 통과로 적지 않습니다."]
    p = 폴더 / f"{이름}.brief.md"
    p.write_text("\n".join(글) + "\n", encoding="utf-8")
    return p


def _기록경로(결과파일) -> str:
    try:
        return str(Path(결과파일).resolve().relative_to(_상태폴더().resolve()))
    except ValueError:
        return Path(결과파일).name


def _사람항목(결과파일) -> list:
    try:
        줄들 = Path(결과파일).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    안, 나온 = False, []
    for 줄 in 줄들:
        if 줄.strip().startswith("## "):
            안 = 줄.strip() == 사람항목머리
            continue
        t = 줄.strip().lstrip("-*0123456789.) ").strip()
        if 안 and t:
            나온.append(t)
    return 나온


def 기록(기능, 세부, 판정, 근거, 결과파일):
    if 판정 not in 판정말:
        sys.exit("  ⛔ 판정은 통과 · 실패 · 사람 중 하나입니다")
    v = 읽기().get((기능, 세부))
    if not v or v["상태"] != "대기" or not v["열쇠"]:
        sys.exit(f"  ⛔ 「{기능} / {세부}」에 설명을 지은 확인 대기가 없습니다 — 먼저 independent_check.py 설명 으로 확인 담당 AI를 띄우십시오")
    try:
        첫 = Path(결과파일).read_text(encoding="utf-8").strip().splitlines()[0]
    except (OSError, IndexError):
        sys.exit("  ⛔ 결과 파일이 없습니다 — 확인 담당 AI가 남긴 결과 파일 경로를 주십시오")
    if v["열쇠"] not in 첫:
        sys.exit("  ⛔ 결과 파일의 첫 줄 열쇠가 설명의 열쇠와 다릅니다 — 확인 담당 AI가 이번 설명으로 쓴 결과가 아닙니다")
    if not (근거 or "").strip():
        sys.exit("  ⛔ 근거 한 줄이 필요합니다 — 무엇을 돌려서 무엇을 봤나")
    상태, 머리 = 판정말[판정]
    사람항목 = _사람항목(결과파일) if 상태 == "완료" else []
    if 판정 == "사람" and not 사람항목:
        사람항목 = [근거.strip()]
    이름표 = (머리 + 근거.strip()) if 상태 == "완료" else 머리
    if 사람항목:
        이름표 += " · 사람 확인은 테스트 단계"
    rows = plan.읽기()
    for r in rows:
        if r["기능"] == 기능 and r["세부기능"] == 세부:
            r["상태"], r["이름표"], r["바뀐날"] = 상태, 이름표, date.today().isoformat()
    plan.쓰기(rows)
    _적기(기능, 세부, 판정, 근거.strip(), v["열쇠"], v["확인말"])
    with open(_기록(), "a", encoding="utf-8") as f:
        f.write("\t".join([date.today().isoformat(), "독립확인", 판정, 근거.strip().replace("\t", " "), _기록경로(결과파일), "", f"{기능} › {세부}"]) + "\n")
    if 사람항목:
        _원문 = (f"{기능} › {세부} — 사람이 직접 확인: " + " / ".join(사람항목)[:300].replace("\t", " ")
                + f" (자세히: {_기록경로(결과파일)})")
        with open(_기록(), "a", encoding="utf-8") as f:
            f.write("\t".join([date.today().isoformat(), "남은것", _원문, 테스트단계, 기능, ""]) + "\n")
        try:
            with open(Path(_기록()).parent / "item-labels.tsv", "a", encoding="utf-8") as f:
                f.write("\t".join([_원문, f"{기능} {세부} 직접 확인".replace("\t", " ")[:80], "새 기능"]) + "\n")
        except OSError:
            pass
    print(f"  · 독립 확인 {판정} — {기능} / {세부} → {상태}" + (f" · 사람 확인 {len(사람항목)}개는 테스트 단계로" if 사람항목 else ""))
    if 판정 == "실패":
        print(f"  [모델] 사용자에게 알리십시오(막지 않습니다): 「{기능} / {세부}」 독립 확인 결과 «{판정}» — {근거.strip()}")


def 안내() -> int:
    소급()
    대기 = 대기목록()
    if not 대기:
        return 0
    here = Path(__file__).resolve()
    print(f"  · 독립 확인 대기 {len(대기)}건 — 만든 대화가 아니라 따로 띄운 확인 담당 AI가 봅니다.")
    for v in 대기[:5]:
        print(f"    - {v['기능']} / {v['세부']}")
    지은 = [v for v in 대기 if v["열쇠"]]
    if 지은:
        print(f"  [모델] 설명을 이미 지은 {len(지은)}건은 확인 담당 AI가 돌고 있으면 결과를 기다리십시오. 같은 건을 또 띄우지 않습니다.")
    안지은 = [v for v in 대기 if not v["열쇠"]]
    if not 안지은:
        return 1
    v = 안지은[0]
    print("  [모델] 하나씩 하십시오. 설명 파일을 짓고, 그 경로만 확인 에이전트에게 주십시오(당신의 설명 · 판단은 덧붙이지 않습니다):")
    print(f"    python3 \"{here}\" 설명 \"{v['기능']}\" \"{v['세부']}\"")
    print("    → Agent 도구 · subagent_type \"nightflight:feature-verifier\" · prompt 「<설명 파일 경로> 를 읽고 그대로 하십시오」")
    print("    에이전트를 띄울 수 없는 도구면 사용자에게 «독립 확인을 못 했습니다»라고 알리고 넘어가십시오. 결과를 대신 적지 않습니다.")
    return 1


def 중요(기능, 뺌=False):
    with open(_기록(), "a", encoding="utf-8") as f:
        f.write("\t".join([date.today().isoformat(), "중요기능뺌" if 뺌 else "중요기능", 기능, "", "", "", ""]) + "\n")
    print(f"  · 「{기능}」 — " + ("중요한 기능에서 뺐습니다" if 뺌 else "중요한 기능으로 적었습니다. 이 기능의 개발 세부기능은 완료할 때 독립 확인을 거칩니다"))


def main(a):
    if not a:
        return 안내()
    k = a[0]
    if k == "목록":
        소급()
        for v in 읽기().values():
            print(f"  {v['상태']:<4} {v['기능']} / {v['세부']}" + (f" — {v['근거']}" if v["근거"] else ""))
        return 0
    if k == "설명" and len(a) >= 3:
        print(설명(a[1], a[2])); return 0
    if k == "기록" and len(a) >= 6:
        기록(a[1], a[2], a[3], a[4], a[5]); return 0
    if k == "근거없음":
        for 기능, 세부 in 근거없는완료():
            print(f"  {기능} / {세부}")
        return 0
    if k == "바뀜":
        for 기능, 세부, 파일 in 바뀐완료():
            print(f"  {기능} / {세부} — {파일}")
        return 0
    if k == "파일" and len(a) >= 4:
        파일연결(a[1], a[2], a[3:]); return 0
    if k == "다시" and len(a) >= 3:
        다시(a[1], a[2]); return 0
    if k == "그대로" and len(a) >= 4:
        그대로(a[1], a[2], a[3]); return 0
    if k in ("중요", "중요뺌") and len(a) >= 2:
        중요(a[1], 뺌=(k == "중요뺌")); return 0
    print(__doc__.split("사용:")[1].split("\n\n")[0])
    return 2


if __name__ == "__main__":
    plan.잠그기()
    sys.exit(main(sys.argv[1:]))
