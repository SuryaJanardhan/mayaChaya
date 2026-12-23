#!/usr/bin/env bash
set -euo pipefail

# mayaChaya — Local Linux Cron Autopilot Runner (daily 5x: 08, 11, 14, 18, 21)
ROOT="/home/surya/Desktop/mayaChaya"
STUDIO="$ROOT/studio"
CATALOG="$STUDIO/src/epics/catalog/scripts_50.json"
PROMPT_FILE="$STUDIO/src/epics/catalog/AUTOPILOT_PROMPT.md"
CONFIG_DIR="$HOME/.config/mayachaya"
ENV_FILE="$CONFIG_DIR/env"
LOG_FILE="$STUDIO/out/autopilot.log"
LOCK_FILE="/tmp/mayachaya_autopilot.lock"

mkdir -p "$STUDIO/out"
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  echo "[$(date -Is)] SKIP: previous autopilot run still active" >> "$LOG_FILE"
  exit 0
fi

if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
fi

echo "[$(date -Is)] === mayaChaya autopilot start ===" >> "$LOG_FILE"

NEXT_JSON="$(python3 - "$CATALOG" <<'PY'
import json, sys
from pathlib import Path
cat = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
entry = next((r for r in cat["scripts"] if r.get("status") == "not_posted"), None)
if not entry:
    print("NONE")
else:
    print(f"{entry['id']}|{entry['title']}|{entry['series']}|{entry.get('local_render') or ''}|{entry.get('review_status') or 'pending_review'}")
PY
)"

if [[ "$NEXT_JSON" == "NONE" ]]; then
  echo "[$(date -Is)] DONE: all 50 scripts already posted" >> "$LOG_FILE"
  python3 "$STUDIO/scripts/notify_mobile.py" \
    --title "mayaChaya: Queue Complete" \
    --message "All 50 scripts in scripts_50.json are posted!" >> "$LOG_FILE" 2>&1 || true
  exit 0
fi

IFS='|' read -r SCRIPT_ID TITLE SERIES LOCAL_RENDER REVIEW_STATUS <<< "$NEXT_JSON"
echo "[$(date -Is)] NEXT: #$SCRIPT_ID ($SERIES) - $TITLE | review=$REVIEW_STATUS | local_render=${LOCAL_RENDER:-NONE}" >> "$LOG_FILE"

VIDEO_PATH=""
if [[ -n "$LOCAL_RENDER" && -f "$ROOT/$LOCAL_RENDER" ]]; then
  VIDEO_PATH="$ROOT/$LOCAL_RENDER"
fi

if [[ -n "$VIDEO_PATH" ]]; then
  if [[ "$REVIEW_STATUS" != "approved" ]]; then
    echo "[$(date -Is)] AWAITING_USER_APPROVAL: #$SCRIPT_ID '$TITLE' ($VIDEO_PATH) — NEVER auto-uploading before owner approves." >> "$LOG_FILE"
    echo "[$(date -Is)] Review in T3: reply 'approve #$SCRIPT_ID' to upload, or 'reject #$SCRIPT_ID: <reason>' to re-edit & re-render." >> "$LOG_FILE"
    python3 "$STUDIO/scripts/notify_mobile.py" \
      --title "mayaChaya Review Needed: #$SCRIPT_ID $TITLE" \
      --message "Open T3 to review #$SCRIPT_ID ($SERIES). Reply approve to post to YT, or reject + reason to re-edit." >> "$LOG_FILE" 2>&1 || true
  else
    CLIENT_SECRETS="${YT_CLIENT_SECRETS_PATH:-$CONFIG_DIR/client_secrets.json}"
    if [[ -f "$CLIENT_SECRETS" ]]; then
      echo "[$(date -Is)] APPROVED! Uploading $VIDEO_PATH to YouTube Shorts..." >> "$LOG_FILE"
      UPLOAD_OUT="$(python3 "$STUDIO/scripts/yt_upload.py" --script-id "$SCRIPT_ID" --video "$VIDEO_PATH" 2>&1)"
      echo "[$(date -Is)] $UPLOAD_OUT" >> "$LOG_FILE"
      YT_URL="$(echo "$UPLOAD_OUT" | awk '/UPLOADED_OK/{print $2}')"
      python3 "$STUDIO/scripts/notify_mobile.py" \
        --title "mayaChaya Posted: $TITLE" \
        --message "Short #$SCRIPT_ID ($SERIES) uploaded: $YT_URL" \
        --url "$YT_URL" >> "$LOG_FILE" 2>&1 || true
    else
      echo "[$(date -Is)] APPROVED (DRY-RUN, no client_secrets.json yet): checking copyright gate on $VIDEO_PATH" >> "$LOG_FILE"
      python3 "$STUDIO/scripts/yt_upload.py" --script-id "$SCRIPT_ID" --video "$VIDEO_PATH" --dry-run >> "$LOG_FILE" 2>&1
    fi
  fi
else
  echo "[$(date -Is)] NEEDS_RENDER: #$SCRIPT_ID has no local MP4 yet. Prompt: $PROMPT_FILE" >> "$LOG_FILE"
  python3 "$STUDIO/scripts/notify_mobile.py" \
    --title "mayaChaya Build Needed: #$SCRIPT_ID" \
    --message "Next script '$TITLE' ($SERIES) needs local render." >> "$LOG_FILE" 2>&1 || true
fi

echo "[$(date -Is)] === mayaChaya autopilot end ===" >> "$LOG_FILE"
