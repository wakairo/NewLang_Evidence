#!/bin/bash
# 使い方: run.sh newlangc   直和（§26.26a）で新しく書けるか。通った物は、確保を1つずつ失敗させて動かす
cd "$(dirname "$0")"; t=$(mktemp -d)
cat >"$t/w.c" <<'C'
#include <stdlib.h>
static int k = -2, n;
static int no(void) { if(k == -2) { const char *e = getenv("K"); k = e ? atoi(e) : -1; } return n++ == k; }
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t);
void *__wrap_malloc(size_t a) { return no() ? 0 : __real_malloc(a); }
void *__wrap_calloc(size_t a, size_t b) { return no() ? 0 : __real_calloc(a, b); }
C
for f in z20 z20_leak z20_twice z20_pointer c27_grow loop_dyn swap_owner; do
 "$1" --check $f.nl >"$t/o" 2>&1 || { echo "$f 断る $(grep -m1 -o 'error.*' "$t/o")"; continue; }
 "$1" $f.nl >"$t/$f.c" && gcc-14 -std=c17 -O1 -w -fsanitize=address,undefined -Wl,--wrap=malloc,--wrap=calloc "$t/$f.c" "$t/w.c" -o "$t/x" || exit 1
 r=; for k in -1 0 1 2 3 4; do K=$k "$t/x" >/dev/null 2>&1 && r="$r 0" || r="$r $?"; done; echo "$f 通る。確保の失敗なし、1〜5回目の失敗で:$r"; done
