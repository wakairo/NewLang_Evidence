#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
repo=wakairo/NewLang_Compiler
read -r head < raw/local-pin.txt
base=a1b7c55afcd6232f9d630ee051df6be8d72d2c08
branch=p2338-fixed-array-spans
for attempt in {1..12}; do
    gh api "repos/$repo/actions/runs?event=pull_request&head_sha=$head&per_page=30" > raw/public-ci-runs.json
    if jq -e --arg head "$head" --arg base "$base" --arg branch "$branch" '
        .workflow_runs | length == 3 and all(
            .event=="pull_request" and .head_sha==$head and .run_attempt==1 and
            .head_branch==$branch and
            any(.pull_requests[]; .number==2342 and .head.sha==$head and .base.sha==$base)
        ) and ([.[].name]|sort)==[
            "Compiler early coding GO (NON-REQUIRED)",
            "Compiler frontend/C17 reference (NO LLVM; PARTIAL)", "Compiler validation"
        ]' raw/public-ci-runs.json >/dev/null; then
        mapfile -t run_ids < <(jq -r '.workflow_runs[].id' raw/public-ci-runs.json)
        for run_id in "${run_ids[@]}"; do
            gh api "repos/$repo/actions/runs/$run_id/jobs?per_page=100" > "raw/public-ci-jobs-$run_id.json"
        done
        jobfiles=()
        for run_id in "${run_ids[@]}"; do
            jobfiles+=("raw/public-ci-jobs-$run_id.json")
        done
        jq -s '[.[].jobs[] | {run_id,id,workflow_name,name,head_sha,run_attempt,status,conclusion,html_url}] | sort_by(.workflow_name,.name)' \
            "${jobfiles[@]}" > raw/public-jobs-summary.json
        if jq -e --arg head "$head" 'length == 10 and all(.head_sha==$head and .run_attempt==1)' raw/public-jobs-summary.json >/dev/null; then
            date -u +%FT%TZ > raw/public-ci-observed-at.txt
            jq -r '.[]|[.run_id,.id,.name,.status,.conclusion]|@tsv' raw/public-jobs-summary.json
            exit 0
        fi
    fi
    sleep 5
done
exit 1
