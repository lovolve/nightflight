#!/usr/bin/env python3
"""야간비행 도구"""
import os, sys, time

기록 = sys.argv[1] if len(sys.argv) > 1 else ""
때 = sys.argv[2] if len(sys.argv) > 2 else ""
기능 = (sys.argv[3] if len(sys.argv) > 3 else "").lower()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from important import 이름분야
까닭 = {
    "개발": "설계가 굳는 마지막 자리입니다. 개발에 들어가면 기능 사이 연결 · 데이터 구조를 바꾸는 값이 몇 배로 커집니다",
    "출시": "출시 뒤에는 사용자 기록과 돈이 걸려 고치기 어렵고, 보안 구멍은 그대로 사용자 피해가 됩니다",
    "결제": "돈이 오가는 기능은 한 번 틀리면 두 번 결제 · 돈 안 내고 쓰기 · 환불 다툼이 됩니다",
    "로그인": "로그인은 남의 계정에 들어가는 길이 생기기 쉬운 자리입니다",
    "개인정보": "개인정보는 한 번 새면 되돌릴 수 없고 법적 책임이 따릅니다",
    "서버권한": "서버 권한을 잘못 열면 아무나 남의 데이터를 읽거나 지울 수 있습니다",
}
if 때 == "기능":
    때 = 이름분야(기능)
if (때 not in 까닭 and 때 != "다시") or not 기록:
    sys.exit(0)

답함, 권한날 = set(), {}
_권함 = os.path.join(os.path.dirname(기록), "internal", "redteam_suggested.tsv")


def _칸들(파일):
    try:
        return [줄.rstrip("\n").split("\t") for 줄 in open(파일, encoding="utf-8", errors="replace")]
    except OSError:
        return []


for c in _칸들(기록):
    if len(c) > 2 and c[1] == "레드팀":
        답함.add(c[2])
for c in _칸들(_권함):
    if len(c) > 1:
        권한날.setdefault(c[1], []).append(c[0])
오늘, 최대 = time.strftime("%Y-%m-%d"), 3


def 권할까(것):
    return 것 not in 답함 and 오늘 not in 권한날.get(것, []) and len(권한날.get(것, [])) < 최대


다시 = 때 == "다시"
if 다시:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import stage_end
    단계 = stage_end.지금(기록) or 0
    지남 = {"개발": 6, "출시": 7}
    때 = next((k for k in 권한날 if k in 까닭 and 권할까(k) and 단계 < 지남.get(k, 9)), "")
if not 때 or not 권할까(때):
    sys.exit(0)
try:
    os.makedirs(os.path.dirname(_권함), exist_ok=True)
    with open(_권함, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d") + "\t" + 때 + "\n")
except OSError:
    pass

이름 = {"개발": "개발에 들어가기 전", "출시": "출시하기 전"}.get(때, "처음 " + 때 + " 기능을 넣을 때")
print("  · 레드팀 권함 — " + 이름 + ": " + 까닭[때] + ".")
print("    [모델] 사용자에게 위 까닭을 한두 줄로 말하고 «개발팀과 보안팀으로 레드팀을 돌려 볼까요? 건너뛰셔도 됩니다»라고 물으십시오. 막지 않습니다.")
print("    [모델] 돌리자고 하시면 «레드팀» 스킬대로 하고 ledger.sh 레드팀 돌림 " + 때 + " \"<찾은 것 요약>\" · 건너뛰자고 하시면 ledger.sh 레드팀 넘김 " + 때 + " 으로 적으십시오.")
if 다시:
    print("    [모델] 전에 권했는데 답이 기록에 없습니다. 이미 돌렸거나 건너뛰기로 했으면 묻지 말고 위 명령으로 적으십시오. 아니면 사용자의 첫 말에 답한 뒤 한 번 물으십시오.")
