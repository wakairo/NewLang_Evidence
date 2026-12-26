#!/bin/bash
# ladder.sh NEWLANGC: time to the original jsmn, step by step from the C of the
# original to what the compiler makes of spans.nl. Each number is the median of
# seven runs of compare.c, which first checks that the results agree.
# direct: C calls the inner function of the generated file, so nothing is copied.
# That is for measurement only; it is not a way to use the library.
cd "$(dirname "$0")"; J=$PWD/../jsmn; W=$(mktemp -d)
for m in check assume; do for s in spans; do
 f=$J/$s.nl
 mkdir $W/$s-$m; $1 --contracts=$m --emit-c-library $W/$s-$m/pank $f || exit 1
 g=$W/$s-$m/pank.c
 # The function that jsmn_parse_all became: the only one with these three parameters
 # that calls the one for strings and is last of its shape.
 sig=$(grep -E '^static int32_t nl_fn_[0-9]+\(nl_type_[0-9]+ \*const nl_local_[0-9]+, const nl_read_span_type_[0-9]+ nl_local_[0-9]+, const nl_type_[0-9]+ nl_local_[0-9]+\);' $g | tail -1)
 fn=$(sed -E 's/.*(nl_fn_[0-9]+)\(.*/\1/' <<< "$sig"); pt=$(sed -E 's/.*\((nl_type_[0-9]+) .*/\1/' <<< "$sig"); ot=$(sed -E 's/.*, const (nl_type_[0-9]+) .*/\1/' <<< "$sig"); jt=$(sed -E 's/.*(nl_read_span_type_[0-9]+) .*/\1/' <<< "$sig")
 st=$(grep -E "^typedef struct .* $ot;" $g | grep -oE 'nl_write_span_type_[0-9]+');
 cat > $W/$s-$m/direct.c <<C
#include "pank.c"
#define JSMN_HEADER
#include "$J/orig.h"
void jsmn_init(jsmn_parser *p) { p->pos = p->toknext = 0; p->toksuper = -1; }
int jsmn_parse(jsmn_parser *p, const char *js, const size_t len, jsmntok_t *t, const unsigned int n)
{
	$ot o = {.tag = t ? 2 : 1}; if (t) o.some = ($st){(void *)t, n};
	return $fn(($pt *)p, ($jt){(const uint8_t *)js, len}, o);
}
C
 { echo "#include \"$J/entry_spans.c\""; echo '#include "pank.c"'; } > $W/$s-$m/entry.c
done; done
run() { # name, compiler, sources and flags
 n=$1 c=$2; shift 2; $c -std=gnu17 -O3 -fno-strict-aliasing -w -I$J $J/compare.c "$@" -o $W/t || { echo "$n $c BUILD"; return; }
 r=$(for i in 1 2 3 4 5 6 7; do $W/t; done); [ $(grep -c '^agree' <<< "$r") = 7 ] || { echo "$n $c: $r" | head -3; return; }
 echo "$c | $n | $(grep -oE 'time to C [0-9.]+' <<< "$r" | awk '{print $4}' | sort -n | sed -n 4p)"; }
for c in gcc-14 clang; do
 run "1 the original in its own object" $c original.c
 run "2 C, shape of spans.nl, only the fields needed" $c shape.c
 run "3 C, shape of spans.nl, whole tokens" $c -DWHOLE shape.c
 for s in spans; do [ -d $W/$s-check ] || continue
 for m in assume check; do
  run "4 $s $m, no copy" $c -I$W/$s-$m $W/$s-$m/direct.c
  sed -E 's/^static (int32_t|uint32_t|uint8_t|_Bool|void|nl_type_[0-9]+) nl_fn/static inline __attribute__((always_inline)) \1 nl_fn/' $W/$s-$m/pank.c > $W/$s-$m/x && mkdir -p $W/i && cp $W/$s-$m/direct.c $W/i && cp $W/$s-$m/pank.h $W/i && mv $W/$s-$m/x $W/i/pank.c
  run "5 $s $m, no copy, every call inlined" $c -I$W/i $W/i/direct.c
  [ $s = spans ] && run "6 $s $m, through the entry (with the copy)" $c -I$W/$s-$m $W/$s-$m/entry.c
 done; done
done; rm -rf $W
