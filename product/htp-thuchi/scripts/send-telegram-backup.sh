#!/usr/bin/env bash
#
# Push SQLite backup archive directly to Telegram chat.
#
set -euo pipefail

env_file="${ENV_FILE:-/docker/hermes-agent-5c1k/data/.env}"
if [ ! -f "$env_file" ]; then
  echo "Missing $env_file"
  exit 1
fi

token=$(grep -E '^TELEGRAM_BOT_TOKEN=' "$env_file" | head -n1 | cut -d= -f2- | tr -d '"' | tr -d '\r')
chat_id=$(grep -E '^TELEGRAM_ALLOWED_USERS=' "$env_file" | head -n1 | cut -d= -f2- | tr -d '"' | tr -d '\r')

file="${1:-}"
caption="${2:-🛡️ HTP Database Backup}"

if [ -z "$file" ] || [ ! -f "$file" ]; then
  echo "Error: file not found: $file"
  exit 1
fi

if [ -n "$token" ] && [ -n "$chat_id" ]; then
  echo "Sending $file to Telegram chat $chat_id..."
  res=$(curl -s -F "chat_id=$chat_id" -F "document=@$file" -F "caption=$caption" "https://api.telegram.org/bot$token/sendDocument")
  ok=$(echo "$res" | grep -o '"ok":true' || true)
  if [ -n "$ok" ]; then
    echo "SUCCESS: Sent to Telegram"
  else
    echo "FAILED: $res"
    exit 1
  fi
fi
