#!/bin/sh
# usage: run.sh <directory of C0 with picotest> <C1 .c file> <work directory> [random cases]
# upstream's tests, then the comparison with C0, under gcc-14 and clang, with and without ASan+UBSan, for signed and unsigned char
set -eu
c0=$1 c1=$2 out=$3 n=${4:-1000000}
here=$(cd "$(dirname "$0")" && pwd)
W="-std=c11 -D_GNU_SOURCE -Wall -Wextra -Wconversion -Wno-sign-conversion -Wshadow -Werror"
R() { for f in phr_parse_request phr_parse_response phr_parse_headers phr_decode_chunked phr_decode_chunked_is_in_data; do printf ' -D%s=%s%s' $f $1 $f; done; }
mkdir -p "$out"
for cc in gcc-14 clang; do
    for o in "-O2" "-O2 -funsigned-char" "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all"; do
        echo 'int main(void) { return 0; }' >"$out/empty.c"
        $cc $o "$out/empty.c" -o "$out/empty" 2>/dev/null || { echo "$cc $o: SKIPPED, no runtime here"; continue; }
        $cc $o $W -I"$here" -c "$c1" -o "$out/c1.o"
        $cc $o -w -I"$here" -I"$c0" "$c0/test.c" "$c0/picotest/picotest.c" "$out/c1.o" -o "$out/up"
        "$out/up" >"$out/up.txt" || { echo "UPSTREAM TEST FAILED"; grep 'not ok' "$out/up.txt"; exit 1; }
        $cc $o $W $(R c1_) -I"$here" -c "$c1" -o "$out/c1r.o"
        $cc $o -w $(R c0_) -I"$c0" -c "$c0/picohttpparser.c" -o "$out/c0r.o"
        $cc $o -std=c11 -w -I"$here" "$here/differ.c" "$out/c0r.o" "$out/c1r.o" -o "$out/differ"
        echo "$cc $o: upstream $(grep -c '^ *ok' "$out/up.txt") ok"
        "$out/differ" "$n" | tail -${LINES_SHOWN:-1}
    done
done
