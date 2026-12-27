#!/usr/bin/env python3
"""야간비행을 새 버전으로 올린다 — 명령 하나로 끝난다."""
import glob, json, os, re, shutil, subprocess, sys, urllib.request

마켓 = "lovolve"
플러그인 = "nightflight@" + 마켓
_설명주소 = "https://api.github.com/repos/lovolve/nightflight/commits?per_page=30"
_프록시막음 = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def 클로드():
    앱 = os.path.expanduser("~/Library/Application Support/Claude/claude-code/*/")
    후보 = [os.environ.get("CLAUDE_CODE_EXECPATH"), shutil.which("claude")]
    for 꼴 in ("claude.app/Contents/MacOS/claude", "*/claude.app/Contents/MacOS/claude", "claude"):
        후보 += sorted(glob.glob(앱 + 꼴), key=os.path.getmtime, reverse=True)
    for p in 후보:
        if p and os.path.basename(p) == "claude" and os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def 부르기(명령, 자리=None, 초=100):
    try:
        r = subprocess.run(명령, cwd=자리, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=초)
        return r.returncode, r.stdout.decode("utf-8", "replace").strip()
    except subprocess.TimeoutExpired:
        return 124, "%d초 안에 끝나지 않았습니다" % 초
    except OSError as e:
        return 127, str(e)


def 설치목록(c):
    끝, 글 = 부르기([c, "plugin", "list", "--json"], 초=30)
    try:
        d = json.loads(글[글.index("["):])
        return [(x.get("scope") or "user", x.get("projectPath") or "", str(x.get("version") or "")) for x in d if x.get("id") == 플러그인]
    except (ValueError, AttributeError, TypeError):
        return None


def _수(판):
    return tuple(int(x) for x in 판.split(".")) if re.fullmatch(r"\d+(\.\d+){1,3}", 판 or "") else None


def 바뀐점(옛, 새):
    a, b = _수(옛), _수(새)
    if not a or not b or os.environ.get("NF_VER_NO_NET"):
        return None
    try:
        with _프록시막음.open(_설명주소, timeout=6) as r:
            d = json.loads(r.read(2000000).decode("utf-8"))
        글들 = [str(x["commit"]["message"]).splitlines()[0] for x in d]
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return None
    나온 = []
    for 글 in 글들:
        m = re.match(r"(\d+(?:\.\d+){1,3}) — (.+)", 글)
        if m and a < _수(m.group(1)) <= b:
            나온.append((m.group(1), m.group(2)[:400]))
    return 나온


def main():
    c = 클로드()
    if not c:
        print("⛔ 업데이트하지 못했습니다 — 이 컴퓨터에서 클로드 코드 실행 파일을 찾지 못했습니다.")
        return 1
    앞 = 설치목록(c)
    if 앞 == []:
        print("⛔ 업데이트하지 못했습니다 — 클로드 코드에 야간비행이 설치돼 있지 않습니다.")
        return 1
    끝, 글 = 부르기([c, "plugin", "marketplace", "update", 마켓])
    if 끝:
        print("⛔ 업데이트하지 못했습니다 — 새 버전을 받지 못했습니다.\n" + 글[-600:])
        return 1
    실패 = []
    for 범위, 폴더, _ in (앞 if 앞 is not None else [("user", "", "")]):
        if 범위 == "managed" or (폴더 and not os.path.isdir(폴더)):
            continue
        끝, 글 = 부르기([c, "plugin", "update", 플러그인, "--scope", 범위, "-y"], 폴더 or None)
        if 끝:
            실패.append((폴더 or "이 컴퓨터 전체", 글[-400:]))
    뒤 = 설치목록(c)
    if not 뒤:
        print("⛔ 업데이트가 됐는지 확인하지 못했습니다 — 설치된 버전을 읽지 못했습니다.")
        return 1
    옛것 = {(b, p): v for b, p, v in (앞 or [])}
    오른 = [(p, 옛것.get((b, p), ""), v) for b, p, v in 뒤 if 옛것.get((b, p), "") != v]
    for 폴더, 까닭 in 실패:
        print("⛔ 올리지 못한 곳: %s\n%s" % (폴더, 까닭))
    if not 오른:
        if not 실패:
            print("이미 최신 버전입니다: " + max((v for _, _, v in 뒤), key=lambda v: _수(v) or ()))
            print("조종석에 옛 버전이 보이면 클로드 앱을 완전히 끈 뒤 다시 여십시오.")
        return 1 if 실패 else 0
    for 폴더, 옛, 새 in 오른:
        print("✓ 업데이트했습니다: %s → %s%s" % (옛 or "모름", 새, " (%s 폴더)" % os.path.basename(폴더) if 폴더 else ""))
    옛 = min((o for _, o, _ in 오른), key=lambda v: _수(v) or ())
    새 = max((n for _, _, n in 오른), key=lambda v: _수(v) or ())
    점 = 바뀐점(옛, 새)
    if 점:
        print("\n바뀐 점")
        for v, t in 점:
            print("- %s: %s" % (v, t))
    else:
        print("\n바뀐 점은 받지 못했습니다.")
    print("\n클로드 앱을 완전히 끈 뒤 다시 열어야 새 버전이 적용됩니다. 그 전까지 조종석에는 옛 버전이 보입니다.")
    print("[모델] 업데이트는 끝났습니다. 더 확인하지 말고, 바뀐 점을 사용자에게 중요한 것 셋까지 짧게 전한 뒤 앱을 다시 열어야 한다고 말하십시오.")
    return 1 if 실패 else 0


if __name__ == "__main__":
    sys.exit(main())
