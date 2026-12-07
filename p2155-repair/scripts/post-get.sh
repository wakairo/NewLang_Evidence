#!/usr/bin/env bash
set -euo pipefail
receipt=$1
body="$receipt.md"
jq -Rs '{body:.}' "$body" > "$receipt.request.json"
gh api --method POST repos/wakairo/NewLang_Compiler/issues/2155/comments \
    --input "$receipt.request.json" > "$receipt.post.json"
id=$(jq -er .id "$receipt.post.json")
gh api "repos/wakairo/NewLang_Compiler/issues/comments/$id" > "$receipt.get.json"
jq -rj .body "$receipt.get.json" | cmp - "$body"
jq -r .html_url "$receipt.get.json"
