#!/usr/bin/env python3
"""기록에 적힌 제품 이름 — 어느 줄이 지금 이름인지는 여기 한 곳에서 정한다."""
import os, re, sys

이름항목 = {"제품이름", "제품명", "앱이름", "앱명", "서비스이름", "서비스명", "이름", "작명", "productname", "appname", "name"}
_임시 = re.compile(r"\s*[(\[（](?=[^)\]）]*(?:임시|가칭|미정|보류|working title|placeholder|temporary|tentative)).*$", re.I)


def _항목맞나(항목):
    return re.sub(r"(확정|결정|변경)$", "", re.sub(r"\s+", "", 항목).lower()) in 이름항목


def _표(기록폴더):
    try:
        with open(os.path.join(str(기록폴더), "feed-labels.tsv"), encoding="utf-8", errors="replace") as f:
            줄 = [l.rstrip("\n").split("\t") for l in f if not l.startswith("#")]
    except OSError:
        return {}
    return {c[0]: (c[1], c[2]) for c in 줄 if len(c) > 2}


def 이름(rows, 기록폴더) -> str:
    표, 지금, 결정임 = _표(기록폴더), "", False
    되돌림 = [(i, r[2]) for i, r in enumerate(rows) if len(r) > 2 and r[1] == "되돌림" and r[2].strip()]
    for i, r in enumerate(rows):
        if len(r) < 3:
            continue
        if r[1] == "앱설정" and r[2] == "앱이름" and len(r) > 3 and r[3].strip():
            if not (결정임 and len(r) > 4 and r[4].strip() == "코드"):
                지금, 결정임 = _임시.sub("", r[3].strip()) or r[3].strip(), False
        elif r[1] == "결정" and r[2] in 표 and _항목맞나(표[r[2]][0]):
            값 = 표[r[2]][1].split(" (")[0].strip()
            if 값 and not any(j > i and (k in r[2] or r[2] in k) for j, k in 되돌림):
                지금, 결정임 = 값, True
    return 지금


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
                n = 이름([l.rstrip("\n").split("\t") for l in f], os.path.dirname(os.path.abspath(sys.argv[1])))
        except OSError:
            n = ""
        if n:
            print(n)
