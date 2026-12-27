#!/usr/bin/env python3
"""영어로 받은 기록 값을 기록이 받는 한국어 값으로 바꾼다 — 기록 값은 한 벌(한국어)로 두고, 말은 두 언어로 받는다.

실패정책 «Not sure yet» 이 «모름»이 아니라 그대로 적혔다. 영어 사용자는 영어로 답하고, AI는 그 말을 그대로 적는다.
⛔ 값 목록(받는 값)은 여기 두지 않는다 — 각 축의 검사가 주인이다. 여기는 «영어 말 → 그 값» 짝만 둔다.

사용:  value_alias.py <축> "<값>"     → 바꾼 값을 찍는다(모르는 말은 그대로 돌려준다 — 거절은 원래 검사가 한다)
       파이썬: import value_alias; value_alias.바꾸기(축, 값)
"""
import re
import sys

짝 = {
    "*": [(r"(not sure( yet)?|don'?t know|unknown|unsure|no idea|tbd|undecided|i'?m not sure)", "모름")],
    "플랫폼": [(r"(iphone|ios|apple)( app)?", "iPhone"), (r"(android|google play)( app)?", "안드로이드"),
             (r"(web|website|web ?site|web app|browser)", "웹"), (r"(chrome |browser )?extensions?|chrome web store|크롬 ?확장( ?프로그램)?", "크롬 확장"), (r"plug-?in", "플러그인"),
             (r"(mac|macos)( app)?", "맥 앱"), (r"windows( app)?", "윈도우 앱"),
             (r"(game store|steam|console)", "게임 상점"), (r"(not (in|on) (a|any) store|no store|not publishing)", "스토어에 안 낸다")],
    "돈받기": [(r"(in-?app( purchase)?|inside the app|iap)", "앱안에서"), (r"(outside( the app)?|external|web checkout)", "밖에서"),
             (r"(free|no|none|not charging|no charge)", "안받는다")],
    "계정종류": [(r"(personal|individual)", "개인"), (r"(company|organization|organisation|business)", "조직"),
              (r"(not yet|none|no account)", "아직없음")],
    "만드는법": [(r"(native|built for (the )?phone)", "전화기에맞게"), (r"(web ?view|wrap(ped)? (the )?(web|website)|website in an app)", "웹을껍데기에")],
    "붙일서비스": [(r"(payment (provider|processor|service)|stripe|paddle|polar|merchant of record)", "결제 대행 서비스"),
               (r"(email|e-mail|send(ing)? email)", "메일 보내기"), (r"(social login|sign in with (google|apple)|oauth)", "소셜 로그인"),
               (r"(ads|advertising)", "광고"), (r"(sms|text messages?)", "문자 보내기"), (r"(maps?)", "지도"), (r"(none|no)", "없음")],
    "웹도구한계": [(r"(none|no)", "없음"), (r"(apple (payment|iap)|in-?app purchase)", "애플결제"), (r"(permission (text|strings?))", "권한문구")],
}


def 바꾸기(축: str, 값: str) -> str:
    if 축 in ("앱이름", "읽은문서"):
        return 값
    if 축 not in 짝:
        v = (값 or "").strip()
        return "모름" if re.fullmatch(짝["*"][0][0], v, re.I) else 값
    조각 = [x.strip() for x in re.split(r"\s*[·,]\s*", 값 or "") if x.strip()]
    out = []
    for c in 조각:
        새 = c
        for 식, 값한 in 짝.get(축, []) + 짝["*"]:
            if re.fullmatch(식, c, re.I):
                새 = 값한
                break
        out.append(새)
    return "·".join(out) if out else (값 or "")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    print(바꾸기(sys.argv[1], sys.argv[2]))
