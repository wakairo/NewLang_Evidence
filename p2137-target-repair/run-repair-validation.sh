#!/usr/bin/env bash
set -euo pipefail
pin=$(sed -n '1p' receipts/repair-pin.txt)
case "$1" in
  normal) bash qualify.sh normal "$pin" ;;
  sanitizers) bash qualify.sh asan "$pin"; bash qualify.sh ubsan "$pin" ;;
  targets) bash capture-target.sh repair-public "$pin" ;;
esac
