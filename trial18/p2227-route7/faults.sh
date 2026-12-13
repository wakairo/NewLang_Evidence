set -euo pipefail
cd "$(dirname "$0")"
mode=$1
dest="$PWD/final/$mode-faults"
mkdir "$dest"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
set -x
for case in a-direct-bound-0 c-exact-aliased-formals d-u16-writer e-return-operand f-mixed-1-0; do
  "$mode/p2119_owned" rollback "first/$case.nl"
  "$mode/p733_driver_test" oom "first/$case.nl"
  "$mode/p694_fault_test" "first/$case.nl" "$dest/$case.c" > "$dest/$case.stdout" 2>"$dest/$case.stderr"
  cat "$dest/$case.stdout"
  ! rg -n 'AddressSanitizer|LeakSanitizer|runtime error:' "$dest/$case.stderr"
  "$mode/newlangc" "first/$case.nl" >"$dest/$case.ordinary.c"
  cmp "$dest/$case.c" "$dest/$case.ordinary.c"
done
"$mode/p733_driver_test" reject first/reject-*.nl
for case in a-direct-bound-0 c-exact-aliased-formals d-u16-writer e-return-operand f-mixed-1-0; do
  "$mode/p2186_entry_gate" observe "first/$case.nl" >"$dest/$case.admitted.c" 2>"$dest/$case.admitted.stderr"
  rg -x 'entry world: 1|quantity (entry plans|probes) after CHECK: 0' "$dest/$case.admitted.stderr"
  cmp "$dest/$case.admitted.c" "$dest/$case.ordinary.c"
  for scenario in root; do
    cp "$dest/$case.c" "$dest/prior.c"
    rc=0
    "$mode/p2186_entry_gate" "$scenario" "first/$case.nl" > "$dest/$case.$scenario.stdout" 2> "$dest/$case.$scenario.stderr" || rc=$?
    echo "$rc" > "$dest/$case.$scenario.status"
    test "$rc" = 1
    test ! -s "$dest/$case.$scenario.stdout"
    rg -q 'V0-C-EVIDENCE' "$dest/$case.$scenario.stderr"
    rg -qx 'quantity probes after CHECK: 0' "$dest/$case.$scenario.stderr"
    rc=0
    "$mode/p2186_entry_gate" "$scenario" "first/$case.nl" "$dest/prior.c" > "$dest/$case.$scenario.named.stdout" 2> "$dest/$case.$scenario.named.stderr" || rc=$?
    echo "$rc" > "$dest/$case.$scenario.named.status"
    test "$rc" = 1
    test ! -s "$dest/$case.$scenario.named.stdout"
    cmp "$dest/$case.c" "$dest/prior.c"
    rm "$dest/prior.c"
  done
done
echo PASS
