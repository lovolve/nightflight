#!/usr/bin/env python3
"""깔린 야간비행 판과 공개된 최신 판을 견준다 — 조종석 맨 위 «업데이트» 칸의 자료다."""
import json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

_PLUGIN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PLUGIN / "tools"))
_주소 = "https://raw.githubusercontent.com/lovolve/nightflight/main/.claude-plugin/plugin.json"
_주기 = 6 * 3600
할말 = "야간비행 업데이트해줘"
_프록시막음 = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _받은자리() -> Path:
    return Path(os.environ.get("NIGHTFLIGHT_HOME") or (Path.home() / ".nightflight")) / "latest_version.txt"


def _판(글) -> tuple:
    return tuple(int(x) for x in str(글).split("."))


def 지금판():
    try:
        v = json.loads((_PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version")
        _판(v)
        return v
    except (OSError, ValueError, TypeError):
        return None


def 낡았나() -> bool:
    p = _받은자리()
    return not p.is_file() or time.time() - p.stat().st_mtime >= _주기


def 받기() -> int:
    if os.environ.get("NF_VER_NO_NET") or not 낡았나():
        return 0
    try:
        with _프록시막음.open(_주소, timeout=3) as r:
            v = json.loads(r.read(65536).decode("utf-8")).get("version")
        if not re.fullmatch(r"\d+(\.\d+){1,3}", str(v)):
            return 1
    except (OSError, ValueError):
        return 1
    p = _받은자리()
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_name("%s.%d.tmp" % (p.name, os.getpid()))
    t.write_text(v + "\n", encoding="utf-8")
    t.replace(p)
    return 0


def 뒤에서받기():
    if os.environ.get("NF_VER_NO_NET") or not 낡았나():
        return
    try:
        subprocess.Popen([sys.executable, "-I", str(Path(__file__).resolve()), "받기"],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        pass


def 상태() -> dict:
    지금 = 지금판()
    try:
        최신 = _받은자리().read_text(encoding="utf-8").strip()
        _판(최신)
    except (OSError, ValueError):
        최신 = None
    if not 지금 or not 최신:
        칸 = "못잼"
    elif _판(지금) < _판(최신):
        칸 = "필요"
    elif _판(지금) > _판(최신):
        칸 = "앞섬"
    else:
        칸 = "최신"
    return {"지금": 지금, "최신": 최신, "상태": 칸, "할말": 할말}


def 자동받기켜짐(집=None) -> bool:
    import update_self
    클 = Path(집 or os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude"))
    for 파일, 칸 in ((클 / "settings.json", "extraKnownMarketplaces"), (클 / "plugins" / "known_marketplaces.json", None)):
        try:
            d = json.loads(파일.read_text(encoding="utf-8"))
            v = ((d.get(칸) or {}) if 칸 else d).get(update_self.마켓, {}).get("autoUpdate")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(v, bool):
            return v
    return False


def 시작안내() -> str:
    s = 상태()
    if s["상태"] != "필요" or 자동받기켜짐():
        return ""
    본 = _받은자리().with_name("update_told")
    try:
        판, 때 = 본.read_text(encoding="utf-8").split()
        if 판 == s["최신"] and time.time() - float(때) < 3 * 86400:
            return ""
    except (OSError, ValueError):
        pass
    try:
        본.write_text("%s %d\n" % (s["최신"], time.time()), encoding="utf-8")
    except OSError:
        return ""
    return ("🔄 **야간비행 새 버전이 있습니다** — 지금 %s · 최신 %s. 이 컴퓨터는 저절로 올라가지 않습니다.\n"
            "   [모델] 이번 답의 끝에 한 번만 물으십시오: «야간비행 새 버전이 나왔습니다. 지금 업데이트합니까?» 선택지는 «업데이트하고 앞으로 자동으로 받기» · «이번만 업데이트» · «나중에».\n"
            "   업데이트를 고르면 `python3 -I %s` 하나만 돌리고 나온 차례대로 전하십시오. 자동으로 받기를 고르면 `~/.claude/settings.json` 의 `extraKnownMarketplaces` 에서 `\"%s\"` 줄에 `\"autoUpdate\": true` 를 더하십시오"
            "(줄이 없으면 `\"%s\": {\"source\": {\"source\": \"github\", \"repo\": \"lovolve/nightflight\"}, \"autoUpdate\": true}`). 다른 내용은 그대로 두고, 고친 뒤 다시 읽어 확인하십시오.\n"
            "   «나중에»를 고르면 더 말하지 않습니다." % (s["지금"], s["최신"], _PLUGIN / "tools" / "update_self.py", __import__("update_self").마켓, __import__("update_self").마켓))


if __name__ == "__main__":
    명령 = sys.argv[1] if len(sys.argv) > 1 else "상태"
    if 명령 == "받기":
        sys.exit(받기())
    if 명령 == "뒤에서받기":
        sys.exit(뒤에서받기() or 0)
    if 명령 == "시작안내":
        print(시작안내())
        sys.exit(0)
    print(json.dumps(상태(), ensure_ascii=False))
