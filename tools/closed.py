#!/usr/bin/env python3
"""야간비행 도구"""


def 닫힌줄(rows) -> dict:
    닫힘, 열림 = {}, []
    for i, r in enumerate(rows):
        if len(r) < 3 or not r[2].strip():
            continue
        if r[1] == "남은것":
            열림.append(i)
        elif r[1] in ("끝냄", "없어짐"):
            정확 = r[1] == "끝냄" and len(r) > 3 and r[3] == "정확"
            for j in [j for j in 열림 if (rows[j][2] == r[2] if 정확 else r[2] in rows[j][2])]:
                닫힘[j] = r[1]
                열림.remove(j)
    return 닫힘
