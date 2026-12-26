#!/bin/bash
# try.sh DIR TESTREV [COUNT] [SEED]: DIR/c0 and DIR/c1 are the two versions with the same change; TESTREV is upstream's commit whose test.c is used
set -u; H=$(cd "$(dirname "$0")" && pwd); D=$(cd "$1" && pwd); n=${3:-100000}; seed=${4:-2559}; W=$(mktemp -d); bad=0
git -C "${UP:-$H/../up}" show "$2:test.c" > "$W/test.c"; cp "${FOUR:-$H/../v2559/move/four}/four.c" "$W/" # without its old copy of the header
names="phr_parse_request phr_parse_response phr_parse_headers phr_decode_chunked phr_decode_chunked_is_in_data"
as() { for f in $names; do printf -- '-D%s=%s%s ' $f $1 $f; done; }
WARN="-std=c11 -D_GNU_SOURCE -Wall -Wextra -Wconversion -Wno-sign-conversion -Wshadow -Werror"
for cc in gcc-14 clang-18; do for o in "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all" "-O3" "-O3 -funsigned-char"; do
  case "$cc $o" in clang*sanitize*) continue;; esac
  I="-I$D/c1 -I$H"
  $cc $o $WARN $I -c "$D/c1/picohttpparser.c" -o "$W/c1.o" || { echo "COMPILER rejects C1 ($cc)"; exit 1; }
  $cc $o -w $I "$W/test.c" "$H/picotest/picotest.c" "$W/c1.o" -o "$W/up" && "$W/up" > "$W/up.txt" || { echo "UPSTREAM TEST fails for C1 ($cc $o)"; grep -B1 '^ *not ok' "$W/up.txt" | head -20; bad=1; }
  $cc $o -w -I"$D/c0" -I"$H" "$W/test.c" "$H/picotest/picotest.c" "$D/c0/picohttpparser.c" -o "$W/up0" && "$W/up0" > "$W/up0.txt" || echo "(upstream test fails for C0 too)"
  for v in c0 c1; do $cc -std=gnu17 $o -w -I"$D/$v" $(as ${v}_) -c "$D/$v/picohttpparser.c" -o "$W/$v.o"; done
  $cc -std=gnu17 $o -w -I"$D/c0" '-DVERSIONS=X(c0_) X(c1_)' "$W/four.c" "$W/c0.o" "$W/c1.o" -o "$W/four"
  T=$("$W/four" $seed $n 2>&1 | tail -4 | cut -c1-600) ; case "$T" in same*) ;; *) bad=1;; esac
  if grep -q _total_read "$D/c0/picohttpparser.h"; then
    $cc -std=gnu17 $o -w -I"$D/c0" "$H/long.c" "$W/c0.o" "$W/c1.o" -o "$W/long" && L=$("$W/long" 2>&1 | tail -2 | cut -c1-300); T="$T; long: $L"; case "$L" in same*) ;; *) bad=1;; esac
  fi
  echo "$cc ${o:0:22}: upstream $(grep -c '^ *ok' "$W/up.txt") ok; $T"
done; done; rm -rf "$W"; exit $bad
