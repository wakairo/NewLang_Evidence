#!/bin/sh
# usage: run.sh COMPILER UTIL-LINUX-GIT WORK      builds the fixed C, the C with the mistake and the Pank version, and runs the upstream tests
set -e
here=$(cd "$(dirname "$0")" && pwd); nl=$1; ul=$2; work=$3; mkdir -p "$work"
O="--auto-features=disabled -Dwidechar=enabled -Dncurses=disabled -Dncursesw=enabled -Dbuild-libsmartcols=enabled -Dbuild-column=enabled -Dbuild-cal=enabled -Dbuild-hexdump=enabled -Dbuild-lsblk=enabled -Dprogram-tests=true -Dc_std=gnu17"
export CC=gcc-14
for v in fixed bad pank; do
  [ -d "$work/$v" ] || git -C "$ul" worktree add -q --detach "$work/$v" b865051
  git -C "$work/$v" checkout -q -- lib include meson.build
  [ $v != bad ] || git -C "$work/$v" checkout -q b865051~1 -- lib/mbsalign.c
  if [ $v = pank ]; then
    python3 "$here/product.py" "$work/$v"
    "$nl" --emit-c-library "$work/$v/lib/mbs" "$here/mbs.nl" --c-header mbs_pank.h
    cp "$here/mbs_pank.h" "$work/$v/lib/"
    sed -i "s|^\tmbsalign.c$|&\n\tmbs.c\n\tmbs_extern.c|" "$work/$v/lib/meson.build"
  fi
  for s in plain san; do
    b="$work/b-$v-$s"
    [ -d "$b" ] || meson setup "$b" "$work/$v" $O $([ $s = plain ] || echo "-Db_sanitize=address,undefined -Db_lundef=false") >/dev/null
    ninja -C "$b" >"$b.log" 2>&1 || { grep -m5 error "$b.log"; exit 1; }
    out=$(cd "$work/$v" && for t in misc/mbsencode $(cd tests/ts && ls -d column/* cal/* libsmartcols/* hexdump/*); do
      [ -f tests/ts/$t ] && ASAN_OPTIONS=detect_leaks=0 bash tests/ts/$t --srcdir="$work/$v" --builddir="$b" 2>&1; done || true)
    echo "$out" > "$b.tests"
    echo "$v $s: $(echo "$out" | grep -cE '\.\.\. OK| OK$') OK, $(echo "$out" | grep -c 'FAILED') FAILED, $(echo "$out" | grep -c SKIPPED) skipped; warnings in mbs*: $(grep -c 'mbs.*warning' "$b.log"); sanitizer: $(cat "$b"/tests/diff/*/* 2>/dev/null | grep -cE 'Sanitizer|runtime error')"
  done
  gcc-14 -std=gnu17 -g -fsanitize=address,undefined -I"$work/$v/include" "$here/bound.c" -o "$work/bound-$v" "$work/b-$v-san/lib/libcommon.a"
  echo "$v: $("$work/bound-$v" prefix)"
  echo "$v, 200000 random strings: $("$work/bound-$v" 1 200000 2>&1 | grep -oE '^[0-9a-f]+$|AddressSanitizer: [a-z-]+|runtime error.*' | head -3 | tr '\n' ' ')"
done
# the mistake of candidate 269, and the same with a constant
for m in 'mb_cur_max()' 'usize(6)'; do
  sed "s/subspan(s, at, left)/subspan(s, at, $m)/; s/^extern(c) type.*/&\nunchecked extern(c) fn mb_cur_max() -> usize;/" "$here/mbs.nl" > "$work/mistake.nl"
  echo "with $m: $("$nl" --check "$work/mistake.nl" 2>&1 || true)"
done
