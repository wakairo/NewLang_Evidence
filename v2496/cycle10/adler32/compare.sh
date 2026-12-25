#!/bin/bash
# compare.sh NEWLANGC ZLIB_DIR [PLAIN.nl]
# plain.nl（None を除いた、範囲だけの版）から出たCを、zlib 1.3.2 の adler32_z と比べる。答えの一致と、速さ。
set -e
d=$(mktemp -d); h=$(dirname "$(realpath "$0")")
"$1" "${3:-$h/plain.nl}" > "$d/p.c"
f=$(grep -oE 'nl_fn_[0-9]+\(const uint64_t nl_local_[0-9]+, const nl_read_span_type_[0-9]+' "$d/p.c" | tail -1)
sed -i 's/^int main(void)/int unused_main(void)/' "$d/p.c"
echo "uint64_t pank_adler(uint64_t a, const uint8_t *p, size_t n) { ${f##* } s = {p, n}; return ${f%%(*}(a, s); }" >> "$d/p.c"
for o in -O2 -O3; do echo "$o"; gcc-14 -std=gnu17 $o -I"$2" "$h/diff.c" "$2/adler32.c" "$d/p.c" -o "$d/x"; "$d/x"; done
rm -r "$d"
