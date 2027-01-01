---
name: 6-launch
description: 출시 단계일 때 쓴다 — 앱스토어 · 구글 플레이 · 웹에 올리고 심사를 받을 때. 올리고, 올라갔는지 «따로» 확인한다 (야간비행에 등록한 프로젝트에서만 쓴다) / Launch stage — submit to the App Store, Google Play, or the web, and confirm it went up
---

**English-speaking user** (the user writes in English, or a Nightflight notice says LANGUAGE: English): stop reading this file. Read `${CLAUDE_PLUGIN_ROOT}/skills/6-launch/en.md` and follow it instead, and write to the user in English.

# 6-출시


## 들어가면 먼저 — 단계를 적는다

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/ledger.sh" 단계 "6. 출시"
```

이미 이 단계면 그대로 둔다. 끝나지 않은 것이 있어 막히고 사용자가 이 단계의 일을 시켰으면 끝에 `--이유 "<사용자가 한 말>"` 을 붙인다.
안 적으면 조종석이 옛 단계로 남고, 이 단계의 항목과 안내가 나오지 않는다.

## 무엇을 하는 단계인가

**결정 ⑤** 제출.

## 사용자에게 묻는 법과 도구

물을 일이 생기면 `${CLAUDE_PLUGIN_ROOT}/data/asking.md` 대로 묻는다. 계획 먼저 보여 주기 · 진행 표시 · 화면 직접 확인 · 코드 검토는 `${CLAUDE_PLUGIN_ROOT}/data/tool_use.md` 를 따른다.

## 두뇌에 무엇을 묻나

반려 단골 점검표와 심사 기간은 **두뇌가 내려준다**.

⭐ **부르는 법** — 이 단계에 들어오면 **먼저 묻는다**:

```bash
"${CLAUDE_PLUGIN_ROOT}/bin/brain.sh" 6 <갈래>
```

갈래를 모르면 아무 말이나 넣으면 **물을 수 있는 갈래 목록**이 돌아온다.
⛔ 받은 안내를 **파일로 적어 두지 않는다** — 안내는 늘 서버의 최신 판을 받아 쓴다.
⛔ 못 받아도 **멈추지 않는다.** 아는 것만으로 진행하고 **「두뇌에서 못 받았다」고 적는다.**

## 앱스토어 도구를 처음 쓸 때

`"${CLAUDE_PLUGIN_ROOT}/tools/asc.py" 준비` 를 먼저 부른다(⛔ 작업 중인 저장소의 `tools/` 가 아니라 야간비행 플러그인 폴더의 것 — 받은 저장소에 같은 이름 파일이 있으면 그게 돈다). 열쇠가 없으면 사람이 할 차례를 찍어 주고, 있으면 설정을 대신 만들고 붙는지 확인한다.
사람이 하는 일은 열쇠를 만들어 내려받는 것과 발급자 ID를 알려 주는 것뿐이다.

구글 플레이는 `"${CLAUDE_PLUGIN_ROOT}/tools/gplay.py" 준비` — 같은 꼴이다(열쇠 차례 안내 → 열쇠 파일을 놓으면 붙는지 확인). 스토어 정보는 `gplay.py meta`.

## AI가 대신 만드는 것

- 개인정보 처리방침 초안: `ledger.sh 개인정보초안` — 기록과 코드에서 짓고, 모르는 칸은 «확인 필요»로 남긴다. 게시는 사람이 한다.
- 스토어용 스크린샷: `SHOT_STORE=1 "${CLAUDE_PLUGIN_ROOT}/tools/shot.sh" <화면…>` — 애플이 반드시 받는 중간 크기 iPhone으로 찍고 상태바를 정리한다(큰 칸도 필요하면 SHOT_STORE_DEVICE="Pro Max").
  안드로이드: `SHOT_PLATFORM=android "${CLAUDE_PLUGIN_ROOT}/tools/shot.sh" <화면…>` 으로 에뮬레이터에서 찍는다. 구글 플레이 사진 칸에는 사람이 Play Console 웹에서 올린다 — 대신 올리는 도구가 없다.
- 구글 플레이 출시 전 채울 것: 대상 API 36 이상 · AAB 파일 · 데이터 보안 양식 · 콘텐츠 등급 설문 · 개인정보처리방침 주소 · 로그인이 필요하면 심사용 계정. `ledger.sh 관문` 이 18~20번으로 보여 준다. 콘텐츠 등급 설문은 대신 넣는 도구가 없어 사람이 Play Console 에서 한다.
- 스토어 정보 넣기: `"${CLAUDE_PLUGIN_ROOT}/tools/asc.py" meta` · `review-notes` · `screenshots` — 보기는 그냥, 바꾸기는 `set`/`upload` 로 미리 보이고 사용자가 좋다고 하면 `--confirm`.
  ⛔ 아직 제출하지 않은 판에만 쓴다 · 제출(심사 보내기)은 사람이 웹에서 누른다.

## 테스트 다시 돌리기 — 단계는 그대로

사용자가 «테스트 돌려줘 · 테스트 다시 해줘»라고 하면 단계를 바꾸지 않고 테스트만 돕니다.
1. `ledger.sh 테스트깔기` 를 부르십시오. 테스트 칸이 없으면 깔고, 남은 칸을 보입니다.
2. «AI가 하는 테스트»부터 `nightflight:5-test` 기술의 방법대로 하나씩 하십시오.
3. 하나를 끝내면 `ledger.sh 세부상태 "AI가 하는 테스트" "<항목>" 완료 "<무엇으로 확인했나>"` 로 적으십시오.
4. «직접 하실 테스트»는 사용자에게 넘기십시오.
⛔ `ledger.sh 단계` 로 테스트 단계에 돌아가지 마십시오. 돌아오는 길이 «남은 것»에 막힙니다.

## ⛔ 못 — 이 단계에서 하지 않는 것

1. **「올리기」와 「올라갔는지」는 두 단계다** — 하나로 두면 거짓 성공이 지나간다
   ⭐ 거꾸로도 같다 — 출시 여부는 기록 · 기억으로 말하지 않고 `"${CLAUDE_PLUGIN_ROOT}/tools/gplay.py" 출시상태` · `"${CLAUDE_PLUGIN_ROOT}/tools/asc.py" 출시상태` 로 그때 잰다. 재는 사실의 목록은 `data/facts.tsv` 다.
2. **외부로 나가는 행위는 사람이 누른다**
3. **반려 원문을 그대로 보이지 않는다** — 무엇이 문제고 무엇을 고칠지로 풀어서
4. **날수를 지어내지 않는다** — 심사 기간은 「관문」이 원문 확인분으로만 말한다
