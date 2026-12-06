LC_ALL=C; export LC_ALL
case "$KIND" in

  등록)
    if [ "$(nf_lang)" = en ]; then _nf_en=1; else _nf_en=""; fi
    _nf_t() { if [ -n "$_nf_en" ]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi; }
    [ -n "$_nf_en" ] && echo "  [모델] LANGUAGE: This user reads English. Write every reply, question, and summary in English, and address the user as \"you\" (no titles). For every Nightflight skill, read the en.md next to its SKILL.md and follow it instead of the Korean SKILL.md. Command output and guidance may be in Korean: read it, but never show Korean to the user unless they wrote it."
    if nf_not_product_root; then
      _nf_t "  지금 열린 곳($(basename "$NF_ROOT"))은 제품 폴더가 아니라서 여기에는 등록하지 않습니다. 제품 폴더를 새로 만들어 거기에 등록합니다." \
            "  The folder open now ($(basename "$NF_ROOT")) is not a product folder, so Nightflight will not register it. It will create a new product folder and register that instead."
      echo "  [모델] 이 순서로 하십시오:"
      _nf_cands="$(for _d in "$HOME" "$HOME/Desktop" "$HOME/Documents" "$HOME/Developer" "$HOME/Projects" "$HOME/projects" "$HOME/code" "$HOME/dev" "$HOME/src" "$HOME/Library/Mobile Documents/com~apple~CloudDocs"; do
          [ -d "$_d" ] && find "$_d" -mindepth 2 -maxdepth 3 -name .git -prune -print 2>/dev/null; done \
        | while IFS= read -r _g; do _r="$(dirname "$_g")"; printf '%s\t%s\n' "$(stat -f %m "$_g" 2>/dev/null || stat -c %Y "$_g" 2>/dev/null || echo 0)" "$_r"; done \
        | sort -s -rn -k1,1 | cut -f2 | awk '!s[tolower($0)]++' | head -5)"
      echo "  [모델]  0) 먼저 이미 만들던 제품이 있는지 묻습니다(선택형 질문 도구가 있으면 그것으로). 있으면 그 폴더를 고르게 하고 2)를 건너뛰어 그 폴더를 3)처럼 등록합니다."
      [ -n "$_nf_cands" ] && printf '%s\n' "$_nf_cands" | sed 's/^/  [모델]     후보(최근에 고친 순): /'
      echo "  [모델]  1) 새로 만드는 제품이면 만들 제품의 이름을 묻습니다. 그 이름이 폴더 이름이 됩니다(영문 소문자 · 숫자 · 하이픈). 등록은 폴더 자리로 묶여 나중에 이름을 바꾸기 어렵다고 한 줄 덧붙입니다."
      echo "  [모델]  2) 홈 폴더 아래에 그 이름으로 폴더를 만듭니다. 이미 있고 비어 있지 않으면, 이미 만들던 제품인지 묻고 아니면 다른 이름을 받습니다."
      echo "  [모델]  3) 그 폴더를 등록합니다: NIGHTFLIGHT_PROJECT_DIR=<새 폴더의 절대 경로> \"\${CLAUDE_PLUGIN_ROOT}/bin/ledger.sh\" 등록"
      echo "  [모델]  4) 대화를 그 폴더로 옮깁니다. 작업 폴더를 옮기는 도구(change_directory)가 있으면(클로드 앱) 그것으로 옮기고,"
      echo "  [모델]     «폴더를 옮겼습니다. 한마디 더 하시면 그 폴더에서 이 컴퓨터 점검부터 시작합니다» 한 줄로 끝냅니다 — 정해진 작업은 옮겨진 다음 턴에 합니다."
      echo "  [모델]     그 도구가 없으면(터미널) 그 폴더로 클로드를 다시 열라고 알리고, 붙여 넣을 한 줄 cd <새 폴더> && claude 를 줍니다 — 다시 열면 첫 대화로 점검이 시작됩니다."
      exit 0
    fi
    case "$NF_ROOT" in /var/folders/*|/private/var/folders/*)
      case "$(mkdir -p "$NF_HOME" 2>/dev/null; cd "$NF_HOME" 2>/dev/null && pwd -P)" in /var/folders/*|/private/var/folders/*) _nf_tmphome=1 ;; *) _nf_tmphome="" ;; esac
      if [ -z "$_nf_tmphome" ]; then
        _nf_t "  지금 열린 곳은 시스템 임시 폴더라서 야간비행에 등록하지 않았습니다. 제품 폴더에서 다시 말씀해 주십시오." \
              "  The folder open now is a system temporary folder, so Nightflight did not register it. Try again from a product folder."
        exit 0
      fi ;;
    esac
    _nf_again=""; _nf_resume=""
    _nf_moved=""; _nf_elsewhere=""
    _nf_pidf="$(head -c 160 "$NF_ROOT/.nightflight-product" 2>/dev/null | tr -d '[:space:]')"
    if ! awk -F'\t' -v r="$NF_ROOT" '$2=="프로젝트"&&$3==r{f=1} END{exit !f}' "$NF_PERSON" 2>/dev/null \
       && awk -F'\t' '$2=="준비끝"{d=1} $2=="단계"&&substr($3,1,1)!="0"{d=1} END{exit !d}' "$STATE" 2>/dev/null \
       && [ -n "$_nf_pidf" ] && ! awk -F'\t' -v n="$_nf_pidf" '$2=="프로젝트"&&$4==n{f=1} END{exit !f}' "$NF_PERSON" 2>/dev/null; then
      _nf_elsewhere=1
      _nf_t "  이 폴더에는 다른 컴퓨터에서 쓰던 야간비행 기록이 있습니다. 단계와 기록은 그대로 이어 쓰고, 이 컴퓨터만 새로 점검합니다." \
            "  This folder has Nightflight records from another computer. Your stage and records carry on; only this computer gets checked."
    elif ! awk -F'\t' -v r="$NF_ROOT" '$2=="프로젝트"&&$3==r{f=1} END{exit !f}' "$NF_PERSON" 2>/dev/null \
       && awk -F'\t' '$2=="준비끝"{d=1} $2=="단계"&&substr($3,1,1)!="0"{d=1} END{exit !d}' "$STATE" 2>/dev/null; then
      mkdir -p "$(dirname "$NF_PERSON")" 2>/dev/null
      printf '%s\t프로젝트\t%s\t\t\t\n' "$(date +%F)" "$(printf '%s' "$NF_ROOT" | tr -d '\t\r\n')" >> "$NF_PERSON" 2>/dev/null
      _nf_moved=1
      _OLDB="$(dirname "$(dirname "$BOARD")")/board.url"
      _nf_myurl="$(python3 -I "$NF_PYDIR/trusted_text.py" 주소 "$(dirname "$STATE")" 2>/dev/null)"; _nf_copy=""
      if [ -n "$_nf_pidf" ] && [ -n "$_nf_myurl" ]; then
        _nf_copy="$(awk -F'\t' -v n="$_nf_pidf" '$2=="프로젝트"&&$4==n{print $3}' "$NF_PERSON" 2>/dev/null | while IFS= read -r _nf_od; do
            [ -n "$_nf_od" ] && [ -d "$_nf_od" ] && [ ! "$_nf_od" -ef "$NF_ROOT" ] || continue
            _nf_ost="$(nf_state_of "$_nf_od" 2>/dev/null)"; [ -n "$_nf_ost" ] || continue
            [ "$(python3 -I "$NF_PYDIR/trusted_text.py" 주소 "$_nf_ost" 2>/dev/null)" = "$_nf_myurl" ] && { echo 1; break; }
          done)"
      fi
      if [ -n "$_nf_copy" ]; then
        git -c core.fsmonitor=false -C "$NF_ROOT" rm --cached -q --ignore-unmatch -- "$BOARD" "$_OLDB" >/dev/null 2>&1 || true
        rm -f "$BOARD" "$_OLDB" "$(dirname "$BOARD")/board.create_asked"
        _nf_t "  이 폴더는 다른 폴더를 복사한 것으로 보입니다(원본이 아직 있습니다). 기록은 그대로 이어 쓰고, 조종석은 따로 만듭니다." \
              "  This folder looks like a copy of another folder (the original still exists). Your records carry on; this folder gets its own cockpit."
      else
        _nf_t "  이 폴더에 야간비행 기록이 이미 있습니다(폴더 이름이나 자리가 바뀐 것으로 보입니다). 기록을 그대로 이어 씁니다." \
              "  This folder already has Nightflight records (its name or location seems to have changed). Continuing with those records."
      fi
      unset _nf_myurl _nf_copy
    fi
    if awk -F'\t' -v r="$NF_ROOT" '$2=="프로젝트"&&$3==r{f=1} END{exit !f}' "$NF_PERSON" 2>/dev/null; then
      _nf_again=1
      _nf_resume="$(awk -F'\t' -v today="$(date +%F)" '
        $2=="등록" { last=substr($1,1,10); done=0; next }
        last!="" && $2=="준비끝" { done=1 }
        last!="" && $2=="단계" && substr($3,1,1)!="0" { done=1 }
        END { if (last!="" && last!=today && !done) print 1 }' "$STATE" 2>/dev/null)"
      if [ -n "$_nf_resume" ]; then
        printf '%s\t등록\t%s\t\t\t\n' "$(date +%F)" "$(basename "$NF_ROOT" | tr -d '\t\r\n')" >> "$STATE"
        _nf_t "  이 폴더는 등록돼 있지만 처음 준비를 끝내지 않았습니다. 준비를 처음부터 이어 갑니다." \
              "  This folder is registered, but its first setup was not finished. Setup will continue from the start."
      elif [ -z "$_nf_moved" ]; then
      _nf_t "  이 폴더는 이미 야간비행에 등록돼 있습니다. 이용권과 제품등록 상태만 새로 읽습니다." \
            "  This folder is already registered with Nightflight. Refreshing only your plan and product slot status."
      fi
      _nf_ss="$(printf '{"source":"startup","session_id":"%s"}' "${NF_SESSION:-${CLAUDE_CODE_SESSION_ID:-}}" | NIGHTFLIGHT_PROJECT_DIR="$NF_ROOT" bash "$NF_PYDIR/session_start.sh" 2>/dev/null \
        | python3 -I -c 'import json,sys
try: print(json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"])
except Exception: pass' 2>/dev/null)"
      if [ -n "$_nf_ss" ]; then
        echo "  [모델] 아래가 새 대화가 받는 시작 안내입니다 — 이것대로 일하십시오."
        printf '%s\n' "$_nf_ss" | sed 's/^/  [모델] /'
      else
        echo "  [모델] 일하기 전에 ledger.sh 결정목록 · ledger.sh 시도목록 · ledger.sh 영향목록 을 읽으십시오."
      fi
    else
      printf '%s\t등록\t%s\t\t\t\n' "$(date +%F)" "$(basename "$NF_ROOT" | tr -d '\t\r\n')" >> "$STATE"
      mkdir -p "$(dirname "$NF_PERSON")" 2>/dev/null
      printf '%s\t프로젝트\t%s\t\t\t\n' "$(date +%F)" "$(printf '%s' "$NF_ROOT" | tr -d '\t\r\n')" >> "$NF_PERSON" 2>/dev/null
      _nf_t "  이 폴더를 야간비행 프로젝트로 등록했습니다." "  This folder is now registered as a Nightflight project."
      _OLDB="$(dirname "$(dirname "$BOARD")")/board.url"
      if [ -f "$BOARD" ] || [ -f "$_OLDB" ]; then
        git -c core.fsmonitor=false -C "$NF_ROOT" rm --cached -q --ignore-unmatch -- "$BOARD" "$_OLDB" >/dev/null 2>&1 || true
        rm -f "$BOARD" "$_OLDB"
        _nf_t "  이 폴더에 들어 있던 조종석 주소를 지웠습니다. 이 제품의 조종석을 새로 만듭니다." \
              "  Removed the cockpit address that came with this folder. A new cockpit will be made for this product."
      fi
      mkdir -p "$NF_HOME" 2>/dev/null; nf_lang > "$NF_HOME/language" 2>/dev/null || true
      _nf_t "  야간비행은 이 폴더에서 여는 모든 대화에서 움직입니다." \
            "  Nightflight runs in every chat you open in this folder."
    fi
    if nf_dev 2>/dev/null && [ -n "${NF_KAN_ANSWER+x}" ]; then _KAN="$NF_KAN_ANSWER"
    else _KAN="$(bash "$NF_PYDIR/license_key.sh" 칸읽기 2>/dev/null || true)"
      [ -n "$_KAN" ] && printf '%s\n' "$_KAN" > "$NF_HOME/license.json" 2>/dev/null; fi
    _BID="$(nf_productid 2>/dev/null | tr -d '[:space:]')"
    NFL="$(nf_lang)" KAN="$_KAN" BID="$_BID" KEYSH="$NF_PYDIR/license_key.sh" PERSON="$NF_PERSON" python3 -I "$NF_PYDIR/register_slots.py"
    [ -n "$_nf_again" ] && [ -z "${_nf_resume:-}" ] && exit 0
    _NAME="$(python3 -I "$NF_PYDIR/name_candidates.py" "$NF_ROOT" 2>/dev/null | head -1 | tr -d '\t\r')"
    [ -n "$_NAME" ] && echo "  [모델] 앱 설정에서 찾은 제품 이름: «$_NAME» — 묻지 말고 ledger.sh 앱설정 앱이름 \"$_NAME\" 코드 로 적은 뒤, 사용자에게 «제품 이름은 앱 설정에 적힌 «$_NAME»(으)로 적었습니다(다르면 말씀해 주십시오)» 한 줄만 전하십시오(영어 사용자에게는 영어로)."
    if [ -n "$_nf_elsewhere" ]; then
      _nf_cur="$(awk -F'\t' '$2=="단계"{v=$3} END{print v}' "$STATE" 2>/dev/null)"
      echo "  [모델] 다른 컴퓨터에서 쓰던 제품입니다(지금 단계: ${_nf_cur:-모름}). 이 순서로만 하십시오:"
      echo "  [모델]  1) 조종석을 만듭니다: $NF_PYDIR/board_push.sh --지금만들기 \"$NF_ROOT\" 를 돌려 나온 차례대로 하십시오."
      echo "  [모델]  2) nightflight:0-diagnose 스킬의 «이 컴퓨터 점검»만 합니다(질문 없이). 본 것을 한 줄로 말합니다. ⛔ ledger.sh 단계 를 부르지 않습니다 — 단계는 그대로 이어 갑니다."
      echo "  [모델]  3) 끝나면 ledger.sh 준비끝 을 부르고, 지금 단계의 일을 이어 갑니다. 제품 질문 · 기획 제안 · 가져오기는 하지 않습니다(이미 기록에 있습니다)."
    else
    _nf_here="$(cd "${PWD:-.}" 2>/dev/null && pwd -P)"; _nf_prod="$(cd "$NF_ROOT" 2>/dev/null && pwd -P)"
    case "$_nf_here/" in "$_nf_prod"/*) _nf_outside="" ;; *) _nf_outside=1 ;; esac
    if [ -n "$_nf_outside" ]; then
      echo "  [모델] ⛔ 대화가 아직 이 제품 폴더 밖($_nf_here)에 있습니다 — 아래 순서를 지금 하지 마십시오. 앞의 순서 안내 4)대로 대화를 이 폴더로 옮기고 그 턴을 끝냅니다."
      echo "  [모델] 옮긴 다음 턴에 이 순서로 하십시오(사용자에게는 등록했다는 것과 칸 안내만 한 줄씩 전합니다):"
    else
      echo "  [모델] 지금 바로 이 순서로 하십시오(사용자에게는 등록했다는 것과 칸 안내만 한 줄씩 전합니다):"
    fi
    echo "  [모델]  ⭐ 할 일 목록을 보이는 앱이면 항목을 조종석 준비 화면과 같은 이름 넷으로 쓰십시오: 폴더 등록 · 이 컴퓨터 점검 · 만들던 자료 읽기 · 첫 할 일 정리."
    echo "  [모델]     목록은 기록과 같은 메시지에서 넘깁니다: ledger.sh 단계 \"0. 진단\" → «이 컴퓨터 점검» 끝 · 가져오기 끝의 ledger.sh 하는중끝 → «만들던 자료 읽기» 끝(만들던 것이 없으면 건너뜀) · ledger.sh 준비끝 → «첫 할 일 정리» 끝."
    echo "  [모델]  1) 조종석을 먼저 만듭니다: $NF_PYDIR/board_push.sh --지금만들기 \"$NF_ROOT\" 를 돌려 나온 차례대로 하십시오(올릴지 묻는 것부터)."
    echo "  [모델]  2) nightflight:0-diagnose 스킬로 이 컴퓨터를 점검하고(질문 없이), 본 것을 한 줄로 말한 뒤 ledger.sh 단계 \"0. 진단\" 으로 적습니다."
    echo "  [모델]  3) 이미 만들던 제품이면(커밋·화면 파일·기획 메모가 있으면) nightflight:import 스킬대로 nightflight:importer 에이전트(소넷 모델 · 사용량을 덜 씀)에게 맡겨 조종석 칸을 코드에서 채우고, 끝나면 ledger.sh 조종석지금 으로 올립니다."
    echo "  [모델]  3-1) 읽어 올 것(진단 · 있으면 가져오기)이 끝나면 «질문하기 전에» ledger.sh 준비끝 을 부릅니다 — «조종석 준비» 화면이 «준비 완료»로 걷히고 조종석이 보입니다. 남은 질문은 그다음에 합니다."
    echo "  [모델]  4) 진단 표의 «제품 질문» 셋을 채웁니다. 가져오기가 코드 · 문서에서 찾아 적은 칸은 묻지 않습니다 — 적은 값과 어디서 읽었는지를 한 줄로 알리고 넘어갑니다. 코드에서도 문서에서도 못 찾은 칸만 아래 ⭐ 대로 한 번에 묶어 묻습니다(ledger.sh 앱설정묻기 의 ①·③·④ 문구):"
    echo "  [모델]     어디에 팔 건가 → ledger.sh 앱설정 플랫폼 \"<답>\" · 돈을 받을 건가 → ledger.sh 앱설정 돈받기 \"<답>\" · 만드는 것의 종류 → ledger.sh 앱설정 만들것 \"<답>\" · 모르시면 \"모름\"으로 적습니다."
    echo "  [모델]  5) 그다음에만 아직 아무것도 안 만든 제품이면 «기획부터 하자»고 제안하고, 받아들이면 nightflight:1-plan 스킬로 갑니다. 진단 표에 답 없는 질문이 남았으면 기획을 제안하지 않습니다."
    echo "  [모델]  ⭐ 서로 기대지 않는 질문(제품 이름 · 파는 곳 · 돈 받기 · 만드는 것의 종류)은 선택형 질문 도구 한 번에 묶어 묻습니다(클로드 코드는 한 번에 4개까지 · data/asking.md). 앞 답에 따라 달라지는 질문만 그 답을 받은 뒤 묻습니다. 도구가 없으면 번호 목록 하나로 묻고, 답 끝에 질문을 글로 늘어놓지 않습니다."
    echo "  [모델]  ⭐ 큰 단계(진단 · 가져오기 · 단계 하나)마다 과정을 보이십시오:"
    echo "  [모델]     시작할 때 대화창에 «지금 ~하고 있습니다» 한 줄 + ledger.sh 하는중 \"<그 말>\" --화면 \"<«~하는 중» 꼴 — 예: 이 컴퓨터 점검하는 중>\" (조종석의 «지금 하는 일» 줄이 됩니다) — 1분 넘게 걸리면 --예상 \"3~5분\" 을 붙이고 «다른 일을 하셔도 됩니다»라고 말합니다"
    echo "  [모델]     하는 동안 찾거나 끝낸 것마다 대화창에 한 줄 + ledger.sh 찾음 \"<그 줄>\" (조종석 «지금 작업» 밑에 쌓입니다 · data/tool_use.md «1분 넘게 걸리는 일»)"
    echo "  [모델]     끝나면 대화창에 «~이 끝났습니다» 한 줄 + ledger.sh 조종석지금 (조종석이 있으면 그 칸을 바로 올립니다 · 작은 걸음마다는 부르지 않습니다)"
    fi
    _nf_rules="$(printf '{}' | NF_RULES_ONLY=1 NF_STATE="$NF_STATE" HERE="$NF_PYDIR" NF_CALL="$(awk -F'\t' '$2=="호칭"{v=$3; s=1} END{if (s) print v}' "$NF_PERSON" 2>/dev/null | tr -d '\000-\037\177')" python3 -I "$NF_PYDIR/session_start.py" 2>/dev/null)"
    [ -n "$_nf_rules" ] && printf '\n  [모델] 이 대화는 등록 전에 열려 대화 시작 안내를 받지 못했습니다. 아래를 이 대화에서 지키십시오.\n%s\n' "$_nf_rules" | sed '3,$s/^/  [모델] /'
    ;;

esac
