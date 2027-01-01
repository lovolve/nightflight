LC_ALL=C; export LC_ALL
nf_stage_guides() {
  _BR="$NF_PYDIR/brain.sh"
  if [ -n "$_SN" ] && [ -x "$_BR" ] && [ -n "${NF_BRAIN_BASE:-}" ] && [ -n "${NF_DOORKEY:-}" ] && [ -z "${NF_NO_BRAIN_LIST:-}" ]; then
    _GL="$(NF_BRAIN_TIMEOUT=4 "$_BR" "$_SN" --목록 2>/dev/null)"
    case "$_GL" in *"못 받았습니다"*|*"could not"*|*"Could not"*) echo "$_GL"; _GL="" ;; esac
    if [ -n "$_GL" ]; then
      echo "  · 이 단계에서 받을 수 있는 안내: $_GL"
      echo "    지금 하는 일에 맞는 것을 골라 바로 받으십시오: brain.sh $_SN <갈래>"
    fi
    if NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 크롬확장인가 2>/dev/null; then
      _CXT="$(printf '%s\n' "$_GL" | tr '·,' '\n\n' | sed 's/^ *//; s/ *$//' | grep '크롬확장$' | head -1)"
      _CXB=""; [ -n "$_CXT" ] && _CXB="$(NF_BRAIN_TIMEOUT=6 "$_BR" "$_SN" "$_CXT" 2>/dev/null)"
      if printf '%s' "$_CXB" | grep -q 'developer.chrome.com'; then
        echo "  · [모델] 크롬 확장 프로그램에만 있는 규칙입니다. 이 단계에서 지키고, 사용자가 정할 것만 여쭈십시오."
        printf '%s\n' "$_CXB" | sed 's/^/    /'
      elif [ "$_SN" != 0 ] && [ "$_SN" != 2 ]; then
        echo "  · [모델] 크롬 확장 안내를 받지 못했습니다. developer.chrome.com/docs/webstore 의 공식 문서를 직접 확인하고 진행하십시오."
      fi
    fi
    if { [ "$_SN" = 1 ] || [ "$_SN" = 3 ]; } && ! awk -F'\t' '$2=="빠진기능"{f=1} END{exit !f}' "$STATE" 2>/dev/null; then
      _MF="$(NF_BRAIN_TIMEOUT=6 "$_BR" 3 설계-처방/빠진기능 2>/dev/null)"
      if printf '%s' "$_MF" | grep -q '| 항목 |'; then
        echo "  · [모델] 다들 있는데 기획에서 빠지는 기능 점검표입니다. 사용자가 말하지 않았어도 이 앱에 해당하는 줄을 먼저 제안하십시오."
        echo "    코드 · 기록 · 앱 종류로 알 수 있는 줄은 알려 드리고, 남은 줄만 data/asking.md 대로 «이 기능도 필요합니다 — 넣겠습니까»로 여쭈십시오."
        echo "    답을 줄마다 적으십시오: ledger.sh 빠진기능 \"<항목>\" 넣음|해당없음|다음번 \"<왜 — 사용자 말씀 또는 근거>\". 넣음이면 기능추가 4 도 하십시오."
        printf '%s\n' "$_MF" | sed 's/^/    /'
      fi
    fi
  fi
}
nf_stage_stop() {
  echo "  · 단계 기록은 그대로입니다. 지금 이 단계의 일을 하고 있다면 아래 안내는 먼저 보십시오." >&2
  nf_stage_guides
  exit 1
}
case "$KIND" in

  단계)
    NAME="${2:?단계 이름 — 0. 진단 · 1. 기획 · 2. 검증 · 3. 설계 · 4. 개발 · 5. 테스트 · 6. 출시 · 7. 수정 · 8. 출시후}"
    _nf_imp=""; NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 첫가져오기 2>/dev/null && _nf_imp=1
    _WHY=""; _nf_opt=""
    for _nf_a in "$@"; do
      if [ "$_nf_opt" = "--이유" ]; then case "$_nf_a" in --*) ;; *) _WHY="$_nf_a" ;; esac; fi
      case "$_nf_a" in --이유=*) _WHY="${_nf_a#--이유=}" ;; esac
      _nf_opt="$_nf_a"
    done
    if [ -z "$_WHY" ] && printf '%s\n' "$@" | grep -q -- '^--이유'; then
      echo "  ⛔ --이유 뒤에 까닭이 없습니다 — 사용자가 한 말을 따옴표로 묶어 적으십시오." >&2; exit 1
    fi
    _SN=$(NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 번호 "$NAME" 2>/dev/null) || _SN=""
    NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 넘기 "$NAME" "$_WHY"; _nf_rc=$?
    [ "$_nf_rc" = 2 ] && exit 1
    [ "$_nf_rc" = 0 ] || nf_stage_stop
    _DEBT=""
    if [ "$_SN" = 4 ] && ! printf '%s\n' "$@" | grep -qx -- '--물었음' && ! NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 첫가져오기 2>/dev/null; then
      _UD="$(NF_STATE="$NF_STATE" python3 -I "$NF_PYDIR/../tools/acceptance.py" 넘어가기전 4 2>/dev/null)"
      if [ -n "$_UD" ]; then printf '%s\n' "$_UD"; exit 1; fi
    fi
    if [ "$_SN" = 2 ]; then
      _MISSI=""
      for _k in 한줄 누구 문제; do awk -F'\t' -v k="$_k" '$2=="제품소개"&&$3==k&&$4!=""{f=1} END{exit !f}' "$STATE" 2>/dev/null || _MISSI="$_MISSI $_k"; done
      if [ -n "$_MISSI" ]; then
        echo "  ⛔ 검증에 들어가기 전에 이 제품을 간단히 적어야 합니다 — 아직:$_MISSI" >&2
        echo "     ledger.sh 제품소개 <한줄|누구|문제|대안|왜지금|해결|뺄것|성공기준|첫사용자|수익> \"<사용자가 읽는 말>\"" >&2
        nf_stage_stop
      fi
    fi
    if [ -n "$_SN" ] && [ "$_SN" -ge 4 ]; then
      _MISS="$(NFTOOLS="$(cd "$NF_PYDIR/../tools" 2>/dev/null && pwd)" python3 -I -c '
import os, sys
sys.path.insert(0, os.environ["NFTOOLS"])
import dependencies as D, plan as P
done = D.연결된기능()
print(" · ".join(sorted({r["기능"] for r in P.읽기() if str(r["단계"]).strip().isdigit() and int(r["단계"]) >= 4 and r.get("출처") != "단계 기본"} - set(done))))' 2>/dev/null)" || _MISS="?"   # 2026-11-28: 단계에 들어가며 깔린 기본 묶음(AI가 하는 테스트 · 스토어 준비 등)은 기능이 아니다 — 세면 5→6 · 6→7 · 7→8 이 늘 막혔다
      _SCR="$(dirname "$STATE")/screens.tsv"
      if ! { [ -f "$_SCR" ] && grep -q $'^화면\t' "$_SCR"; } && ! awk -F'\t' '$2=="화면없음"&&$3!=""{f=1} END{exit !f}' "$STATE" 2>/dev/null; then
        if [ -n "$_WHY" ]; then _DEBT="화면 설계서 적기(화면 목록 · 화면마다 들어갈 기능 · 화면 사이 이동)"
        else
          echo "  ⛔ 개발에 들어가기 전에 화면 설계서가 있어야 합니다 — 화면 목록 · 화면마다 들어갈 기능 · 화면 사이 이동." >&2
          echo "     화면이 없는 앱이면 이유를 밝혀 주십시오." >&2
          echo "     화면: ledger.sh 화면 <이름> <설명> · 화면요소 <화면> <설명> <기능> [세부기능] · 화면그림 <화면> <번호> <꼴> <실제 문구> · 화면이동 <화면> <다음> <무엇을 하면> · 없으면: ledger.sh 화면없음 <이유>" >&2
          echo "     화면마다: 화면언제 <화면> <언제 보나> · 화면하는일 <화면> <하는 일> · 줄인 이름이면 화면이름 <화면> <풀어 쓴 이름> · 갈리면 화면갈림 <화면> <물음>(이동 조건은 «예» · «아니오 · …»)" >&2
          nf_stage_stop
        fi
      fi
      if [ "$_MISS" = "?" ]; then
        echo "  ⚠️ 기능 사이 연결을 따져 봤는지 재지 못했습니다 — 막지 않고 넘어갑니다." >&2
      elif [ -n "$_MISS" ]; then
        if [ -n "$_WHY" ]; then _DEBT="${_DEBT:+$_DEBT · }기능마다 다른 기능과의 연결 적기($_MISS)"
        else
          echo "  ⛔ 이 단계로 가기 전에 기능마다 다른 기능과 어떻게 엮이는지 적어야 합니다 — 아직: $_MISS" >&2
          echo "     엮이면 「ledger.sh 영향」, 안 엮이면 「ledger.sh 독립 <기능> <이유>」" >&2
          nf_stage_stop
        fi
      fi
    fi
    if [ "$_SN" = 3 ]; then
      _P12="$(awk -F'\t' '$1=="1"||$1=="2"{n++} END{print n+0}' "$(dirname "$STATE")/plan.tsv" 2>/dev/null)"
      [ "${_P12:-0}" = 0 ] && echo "  ⚠️ 기획 · 검증 표가 비어 있습니다 — 설계로 넘어가지만, 무엇을 왜 만드는지가 조종석에 안 남습니다. 가져오는 앱이면 기획 · 검증에서 정한 것도 채워 주십시오." >&2
    fi
    [ -n "$_WHY" ] && NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 건너뜀적기 "$NAME" "$_WHY" >/dev/null 2>&1
    _nf_names=(진단 기획 검증 설계 개발 테스트 출시 수정 출시후)
    case "$_SN" in [0-8]) case "$NAME" in "$_SN"|"${_nf_names[$_SN]}"|"$_SN.${_nf_names[$_SN]}") NAME="$_SN. ${_nf_names[$_SN]}" ;; esac ;; esac
    _nf_cur="$(awk -F'\t' '$2=="단계"{v=$3} END{print v}' "$STATE" 2>/dev/null)"
    if [ "$_nf_cur" = "$NAME" ]; then
      echo "  · 이미 이 단계입니다: $NAME"
    else
      printf '%s\t단계\t%s\t\t\n' "$(date +%F)" "$NAME" >> "$STATE"
      echo "  · 단계: $NAME"
    fi
    if [ -n "$_DEBT" ] && [ "$_nf_cur" != "$NAME" ]; then
      "$0" 남은것 "설계에서 두고 온 일 — $_DEBT" "" "설계" --화면 "설계에서 빠진 내용 채우기" --종류 "안 보이는 작업" >/dev/null 2>&1 || true
      echo "  · 설계에서 두고 온 일을 남은 것에 적었습니다: $_DEBT"
    fi
    _nf_was="$(NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 번호 "$_nf_cur" 2>/dev/null)" || _nf_was=""
    for _nf_k in 5 6 7 8; do
      case "$_SN" in 5|6|7|8) ;; *) break ;; esac
      if [ "$_nf_k" = "$_SN" ] || { [ "$_nf_k" -le 6 ] && [ "$_nf_k" -lt "$_SN" ] && [ -n "$_nf_was" ] && [ "$_nf_was" -lt "$_nf_k" ] \
           && [ -z "$_nf_imp" ]; }; then
        NF_STATE="$NF_STATE" python3 -I "$NF_PYDIR/../tools/plan.py" 단계기본 "$_nf_k" 2>/dev/null || true
      fi
    done
    python3 -I "$NF_PYDIR/new_product_guide.py" "$STATE" 단계 2>/dev/null || true
    board_nudge 단계
    nf_stage_guides
    if [ "$_SN" = 1 ] || [ "$_SN" = 0 ]; then
      if [ "$_SN" = 0 ]; then _APPQ=$(NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 진단빈것 2>/dev/null)
      else _APPQ=$(NF_LEDGER="$STATE" python3 -I "$NF_PYDIR/../tools/stage_end.py" 앱설정빈것 2>/dev/null); fi
      if [ -n "$_APPQ" ]; then
        if [ "$_SN" = 0 ]; then echo "  · 진단의 남은 질문(기획을 권하기 전에 묻습니다) — 아직 안 정한 앱 설정: $_APPQ"; else echo "  · 기획의 첫 질문 — 아직 안 정한 앱 설정: $_APPQ"; fi
        echo "    [모델] ledger.sh 앱설정묻기 를 불러 나온 질문 가운데 이미 적힌 칸은 빼고, 서로 기대지 않는 질문은 선택형 질문 도구(클로드 코드는 AskUserQuestion) 한 번에 묶어(4개까지) 여쭙고, 답을 ledger.sh 앱설정 으로 적으십시오. 출시 준비의 오래 걸리는 일(개발자 계정 · 사업자 번호)이 이 답에서 미리 시작됩니다."
      fi
    fi
    case "$_SN" in
      3) python3 -I "$NF_PYDIR/standard_first_task.py" "$STATE" 2>/dev/null || true
         python3 -I "$NF_PYDIR/model_suggest.py" "" 설계 2>/dev/null || true ;;
      4) python3 -I "$NF_PYDIR/redteam_suggest.py" "$STATE" 개발 2>/dev/null || true ;;
      6) python3 -I "$NF_PYDIR/redteam_suggest.py" "$STATE" 출시 2>/dev/null || true ;;
    esac
    exec "$0" 전제점검
    ;;

  단계연결)
    LBL="${2:?프로젝트의 단계 이름 — 기록에 적힌 그대로}"
    IDX="${3:?9단계 번호 0~8 (0진단 1기획 2검증 3설계 4개발 5확인 6출시 7수정 8출시후)}"
    case "$IDX" in [0-8]) ;; *) echo "  번호는 0~8 입니다." >&2; exit 1 ;; esac
    MAP="$(dirname "$STATE")/stage-map.tsv"
    touch "$MAP"
    python3 -I - "$MAP" "$LBL" "$IDX" <<'NFPY' || { echo "  ⛔ 단계 연결을 적지 못했습니다." >&2; exit 1; }
import fcntl, os, sys
m, k, i = sys.argv[1], sys.argv[2], sys.argv[3]
with open(m + ".lock", "a") as 잠:
    fcntl.flock(잠, fcntl.LOCK_EX)
    try:
        줄 = [l for l in open(m, encoding="utf-8", errors="replace").read().splitlines() if l.split("\t")[0] != k]
    except OSError:
        줄 = []
    t = "%s.tmp.%d" % (m, os.getpid())
    open(t, "w", encoding="utf-8").write("".join(x + "\n" for x in 줄 + [k + "\t" + i]))
    os.replace(t, m)
NFPY
    NAMES="진단 기획 검증 설계 개발 테스트 출시 수정 출시후"
    echo "  · 「$LBL」 → $IDX-$(echo $NAMES | cut -d' ' -f$((IDX+1)))"
    ;;

  단계확인)
    SNUM="${2:?어느 단계 0~8}"
    WHAT="${3:?무엇을 확인했나 — 제품 언어로 한 줄}"
    HOW="${4:?상태 — 단계마다 받는 말이 다릅니다}"
    case "$SNUM" in
      0) OKS="됨 안됨 예고 모름" ;;
      1) OKS="정함 아직" ;;
      5) OKS="봤음 안됨 폰필요" ;;
      6) OKS="됨 남음 막힘" ;;
      7) OKS="고침 고치는중 모름" ;;
      8) OKS="읽음 답초안 올림" ;;
      2) echo "  ⛔ 2-검증은 「검증」으로 적습니다 — 확인됨·치명적과 틀을 같이 받습니다." >&2; exit 2 ;;
      3) echo "  ⛔ 3-설계는 「설계」·「갈래」로 적습니다." >&2; exit 2 ;;
      4) echo "  ⛔ 4-개발은 「됐다」·「기능연결」로 적습니다 — 상태 지도가 그걸 그립니다." >&2; exit 2 ;;
      *) echo "  ⛔ 단계는 0~8 입니다." >&2; exit 2 ;;
    esac
    case " $OKS " in
      *" $HOW "*) ;;
      *) echo "  ⛔ 「$HOW」는 $SNUM 단계에서 받을 수 없습니다 — 받는 말: $OKS" >&2; exit 2 ;;
    esac
    printf '%s\t단계확인\t%s\t%s\t%s\t%s\n' "$(date +%F)" "$WHAT" "${5:-}" "$HOW" "$SNUM" >> "$STATE"
    echo "  · 기록에 남김 [$SNUM단계·$HOW] $WHAT"
    case "$SNUM" in 5|6|7|8) NF_STATE="$NF_STATE" python3 -I "$NF_PYDIR/../tools/plan.py" 단계기본 "$SNUM" >/dev/null 2>&1 || true
                             NF_STATE="$NF_STATE" python3 -I "$NF_PYDIR/../tools/plan.py" 단계확인잇기 "$SNUM" "$WHAT" "$HOW" 2>/dev/null || true ;; esac
    ;;

  검증)
    WHAT="${2:?무엇을 봤나 — 한 줄로}"
    JUDGE="${3:?확인됨 또는 치명적}"
    WHY="${4:?근거 — 어디서 봤나. 출처가 없으면 그건 내 짐작이다}"
    FRAME="${5:-}"
    if [ -z "$FRAME" ]; then
      echo "  ⛔ 틀을 안 적으면 받지 않습니다." >&2
      echo "     조사 전에 넷을 적습니다 — **누구 말인가(모집단) · 몇 개(표본) ·" >&2
      echo "     무엇 대비(분모) · 무엇이 좋은 것인가(결과변수)**." >&2
      echo "     ⚠️ 첫째가 «누구 말인가»입니다. 나머지 셋을 정확히 지켜도" >&2
      echo "     엉뚱한 사람들을 조사하면 답이 통째로 틀립니다." >&2
      exit 2
    fi
    case "$JUDGE" in
      확인됨|치명적) ;;
      *) echo "  ⛔ 「$JUDGE」는 받을 수 없습니다 — «확인됨» 또는 «치명적»입니다." >&2
         echo "     진행·수정·접기는 **사용자가 내시는 결정**이라 「결정」으로 적습니다." >&2
         exit 2 ;;
    esac
    screen_need 0 "$WHAT" 검증
    printf '%s\t검증\t%s\t%s\t%s\t%s\n' "$(date +%F)" "$WHAT" "$WHY" "$JUDGE" "$FRAME" >> "$STATE"
    screen_save "$WHAT"
    echo "  · 기록에 남김 [검증·$JUDGE] $WHAT"
    ;;

  설계)
    WHAT="${2:?어느 기능}"
    WHERE="${3:?넣음 · 뺌 · 다음번}"
    WHY="${4:?왜 — 사용자 말씀을 그대로. 인용이 없으면 그건 내 판단이다}"
    case "$WHERE" in
      넣음|뺌|다음번) ;;
      *) echo "  ⛔ 「$WHERE」는 받을 수 없습니다 — «넣음»·«뺌»·«다음번» 셋입니다." >&2; exit 2 ;;
    esac
    printf '%s\t설계\t%s\t%s\t%s\t\n' "$(date +%F)" "$WHAT" "$WHY" "$WHERE" >> "$STATE"
    echo "  · 기록에 남김 [설계·$WHERE] $WHAT"
    ;;

  빠진기능)
    WHAT="${2:?어느 항목 — 점검표의 항목 이름}"
    ANS="${3:?넣음 · 해당없음 · 다음번}"
    WHY="${4:?왜 — 사용자 말씀을 그대로, 또는 코드·기록에서 본 근거}"
    case "$ANS" in
      넣음|해당없음|다음번) ;;
      *) echo "  ⛔ 「$ANS」는 받을 수 없습니다 — «넣음»·«해당없음»·«다음번» 셋입니다." >&2; exit 2 ;;
    esac
    printf '%s\t빠진기능\t%s\t%s\t%s\n' "$(date +%F)" "$WHAT" "$ANS" "$WHY" >> "$STATE"
    echo "  · 기록에 남김 [빠진 기능·$ANS] $WHAT"
    [ "$ANS" = 넣음 ] && echo "    설계표에도 넣으십시오: ledger.sh 기능추가 4 \"$WHAT\""
    ;;

  빠진기능목록)
    awk -F'\t' '$2=="빠진기능"&&$3!=""{ if(!($3 in a)) o[++n]=$3; a[$3]=$4 " — " $5 } END{ if(n) print "  정한 것 " n "줄"; for(i=1;i<=n;i++) print "  ✓ " o[i] ": " a[o[i]]; if(!n) print "  · 아직 정한 줄이 없습니다." }' "$STATE" 2>/dev/null
    _MF="$(NF_BRAIN_TIMEOUT=6 "$NF_PYDIR/brain.sh" 3 설계-처방/빠진기능 2>/dev/null)"
    if printf '%s' "$_MF" | grep -q '| 항목 |'; then
      printf '%s\n' "$_MF" | sed 's/^/    /'
      echo "  [모델] 위 표에서 아직 안 정한 줄만 정하십시오. 줄마다: ledger.sh 빠진기능 \"<항목>\" 넣음|해당없음|다음번 \"<왜>\". 넣음이면 기능추가 4 도 하십시오."
    else
      echo "  ⚠️ 점검표를 서버에서 못 받았습니다. 점검이 끝난 것이 아닙니다 — 잠시 뒤 다시 부르십시오."
    fi
    ;;

  갈래)
    TOPIC="${2:?무엇을 고르나 — 배색·레이아웃 같은}"
    NAME="${3:?갈래 이름}"
    SRC="${4:?출처와 실측값 — 「모던하게」 같은 말은 안 받습니다}"
    PICK="${5:-}"
    if awk -F'\t' -v k="$TOPIC — $NAME" '$2=="갈래" && $3==k{f=1} END{exit !f}' "$STATE" 2>/dev/null; then
      if [ -n "$PICK" ]; then
        printf '%s\t갈래\t%s\t%s\t고름\t%s\n' "$(date +%F)" "$TOPIC — $NAME" "$SRC" "$NAME" >> "$STATE"
        echo "  · 고르신 것으로 적었습니다 — $TOPIC — $NAME"
      else
        echo "  ⚠️ 「$TOPIC — $NAME」은 이미 적혀 있습니다 — 또 적지 않습니다."
      fi
      exit 0
    fi
    printf '%s\t갈래\t%s\t%s\t%s\t%s\n' "$(date +%F)" "$TOPIC — $NAME" "$SRC" "${PICK:+고름}" "$NAME" >> "$STATE"
    N=$(awk -F'\t' -v k="$TOPIC — " '$2=="갈래" && index($3,k)==1{n++} END{print n+0}' "$STATE")
    echo "  · 기록에 남김 [갈래] $TOPIC — $NAME${PICK:+  (고르셨습니다)}"
    if [ "$N" -lt 2 ]; then
      echo "     ⚠️ 「$TOPIC」 갈래가 아직 **하나뿐**입니다 — 하나만 내면 고르시는 게 아닙니다."
    elif [ "$N" -gt 3 ]; then
      echo "     ⚠️ 「$TOPIC」 갈래가 **$N개**입니다 — 다섯을 넘으면 못 고르십니다."
    fi
    ;;

  단계옮김)
    KEY="${2:?어느 줄인가 — 일부 글자}"
    TO="${3:?옮길 단계 라벨 — 예: 2. 검증}"
    [ -f "$STATE" ] && awk -F'\t' -v k="$KEY" '($2=="남은것"||$2=="됐다") && index($3,k){f=1} END{exit !f}' "$STATE" \
      || { echo "  「$KEY」이 들어간 «남은것/됐다»를 못 찾았습니다." >&2; exit 1; }
    printf '%s\t단계옮김\t%s\t%s\t\t\n' "$(date +%F)" "$KEY" "$TO" >> "$STATE"
    echo "  · 단계를 옮겼습니다: 「$KEY」 → $TO"
    ;;
esac
