#!/bin/bash
# Proves level 1 (LEVEL1.md) of ./shelf.c. Prints one line per check: ok, or the open goals.
# Exit status 0 only if everything is ok.
eval "$(opam env --switch=fc 2>/dev/null)"
[ -f shelf.c ] && [ -f run.h ] || { echo "run it where shelf.c and run.h are"; exit 1; }
t=$(mktemp -d) || exit 1; trap 'rm -rf "$t"' EXIT
bad=0
line() { if [ -z "$2" ]; then echo "$1: ok"; else bad=1; echo "$1: OPEN"; echo "$2" | sed 's/^/    /'; fi; }

# 1. Frama-C writes the run-time checks into the program. The checks for unsigned wrap and lost high
# bits become `check`: proved like `assert`, but never assumed afterwards. That matters because three of
# them are false on purpose (the comments "wanted" in shelf.c); exactly these three texts are taken out.
frama-c -machdep gcc_x86_64 -cpp-extra-args=-I. -rte -warn-unsigned-overflow -warn-unsigned-downcast \
  -warn-signed-downcast -no-warn-unaligned-pointer shelf.c -print -ocode "$t/x.c" >"$t/rte.log" 2>&1 ||
  { cat "$t/rte.log"; echo "WP: OPEN, Frama-C cannot read shelf.c"; exit 1; }
perl -0pi -e '
  s/assert(\s+rte:\s+unsigned_)/check$1/g;
  my $max = qr/\s*18446744073709551615;\s*\*\//;
  s/\/\*@\s*check\s+rte:\s+unsigned_overflow:\s*h \* 33 ≤$max//;
  s/\/\*@\s*check\s+rte:\s+unsigned_overflow:\s*\(size_t\)\(h \* 33\) \+ \(size_t\)\*\(at \+ i\) ≤$max//;
  s/\/\*@\s*check\s+rte:\s+unsigned_downcast:\s*\(size_t\)\(v >> \(int\)\(8 \* \(int\)\(\(int\)\(size - 1\) - i\)\)\) ≤ 255;\s*\*\///;
' "$t/x.c"

# 2. WP. Not counted here: termination (not level 1), "dangling" (WP does not know it; the bytes of `in`
# are no pointers), and `freeable` (that is checks 3 and 4).
frama-c -machdep gcc_x86_64 -wp -wp-model Typed+Cast -wp-no-filter-init -wp-cache none \
  -wp-prop=-@terminates,-danglingness,-freeable -wp-prover alt-ergo,z3,cvc5 -wp-par 3 -wp-timeout 30 \
  "$t/x.c" >"$t/wp.log" 2>&1; status=$?
open=$(grep -E '^\[wp\] \[(Timeout|Unknown|Failed|Failure|Stepout|Invalid)' "$t/wp.log")
grep -q 'Proved goals' "$t/wp.log" && [ $status = 0 ] || open="$open
WP did not finish: $(tail -n 3 "$t/wp.log")"
for f in get put slot_of find add drop read_all write_all run; do
  line "WP $f (L1a, L1b)" "$(echo "$open" | grep "typed_cast_${f}_")"
done
line "WP everything else" "$(echo "$open" | grep -vE 'typed_cast_(get|put|slot_of|find|add|drop|read_all|write_all|run)_' | grep .)"

# 3. CBMC on run, for every n and every failing allocation. read_all and write_all are replaced: WP proves
# (`assigns`) that they leave the pointers items and heads alone. The stub also checks what `admit P4` says.
cat >"$t/h.c" <<'C'
#include "shelf.c"
int nondet_int(void); size_t nondet_size(void); _Bool nondet_bool(void);
int stub_read_all(struct shelf *s, const uint8_t *in, size_t n) {
    size_t k = nondet_size();
    __CPROVER_assert(__CPROVER_w_ok(s->items, s->slots * sizeof *s->items), "P4: items has the size");
    __CPROVER_assert(__CPROVER_w_ok(s->heads, s->slots * sizeof *s->heads), "P4: heads has the size");
    __CPROVER_assert(!__CPROVER_same_object(s->items, s->heads), "P4: separated");
    if (k < s->slots) __CPROVER_assert(s->heads[k] == 0, "P4: heads is zero");
    s->count = nondet_size();
    return nondet_int();
}
bool stub_write_all(const struct shelf *s, uint8_t *out, size_t cap, size_t *used) {
    __CPROVER_assert(__CPROVER_r_ok(s->items, s->slots * sizeof *s->items), "items still readable");
    if (nondet_bool()) *used = nondet_size();
    return nondet_bool();
}
bool stub_bare(const struct shelf *s) {
    __CPROVER_assert(__CPROVER_r_ok(s->items, s->slots * sizeof *s->items), "items still readable");
    return nondet_bool(); }
int main(void) {
    size_t n = nondet_size(), cap = nondet_size(), used; uint8_t in[1], out[1];
    __CPROVER_assume(n <= (size_t)1 << 62 && cap <= (size_t)1 << 62);
    run(in, n, out, cap, &used);
}
C
cb="cannot build"
if goto-cc -I. -o "$t/a.gb" "$t/h.c" >"$t/cb.log" 2>&1 &&
   goto-instrument --replace-calls read_all:stub_read_all --replace-calls write_all:stub_write_all --replace-calls bare:stub_bare \
     "$t/a.gb" "$t/b.gb" >>"$t/cb.log" 2>&1; then
  timeout 300 cbmc "$t/b.gb" --malloc-may-fail --malloc-fail-null --memory-leak-check --pointer-check \
    --bounds-check --unsigned-overflow-check --signed-overflow-check --conversion-check \
    --unwind 3 --unwinding-assertions >"$t/cbmc.log" 2>&1
  if grep -q '^VERIFICATION SUCCESSFUL' "$t/cbmc.log"; then cb=
  else cb=$(grep 'FAILURE$' "$t/cbmc.log" || tail -n 5 "$t/cbmc.log"); fi
else cb="cannot build: $(tail -n 5 "$t/cb.log")"; fi
line "CBMC run (L1d, P4 as used)" "$cb"

# 4. The replaced functions neither allocate nor release.
goto-instrument --call-graph "$t/a.gb" >"$t/calls" 2>&1
line "only run allocates or releases (L1d)" "$(grep -E -- '-> (malloc|calloc|realloc|free|aligned_alloc|strdup|strndup|alloca)$' "$t/calls" | grep -v '^run ->'
  grep -q '^run -> free$' "$t/calls" || echo 'no call graph')"
exit $bad
