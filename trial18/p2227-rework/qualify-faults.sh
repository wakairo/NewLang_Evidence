#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mode=$1
dest="$PWD/rework/qualified/$mode-faults"
mkdir "$dest"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
set -x
sources=(
  first/a-direct-bound-0.nl
  first/c-exact-aliased-formals.nl
  first/d-u16-writer.nl
  first/e-return-operand.nl
  first/f-mixed-1-0.nl
  rework/first/b-direct-effects.nl
  rework/first/compat-scalar-field.nl
  rework/first/compat-field-scalar.nl
)
for source in "${sources[@]}"; do
  name="$(basename "$source" .nl)"
  "$mode/p2119_owned" rollback "$source"
  "$mode/p733_driver_test" oom "$source"
  "$mode/p694_fault_test" "$source" "$dest/$name.c" >"$dest/$name.stdout" 2>"$dest/$name.stderr"
  cat "$dest/$name.stdout"
  ! rg -n 'AddressSanitizer|LeakSanitizer|runtime error:' "$dest/$name.stderr"
  "$mode/newlangc" "$source" >"$dest/$name.ordinary.c"
  cmp "$dest/$name.c" "$dest/$name.ordinary.c"
  "$mode/p2186_entry_gate" observe "$source" >"$dest/$name.admitted.c" 2>"$dest/$name.admitted.stderr"
  rg -x 'entry world: 1|quantity (entry plans|probes) after CHECK: 0' "$dest/$name.admitted.stderr"
  cmp "$dest/$name.admitted.c" "$dest/$name.ordinary.c"
done
"$mode/p733_driver_test" reject first/reject-*.nl rework/first/{b-wrong-type,d-unused-collision,d-used-collision}.nl
echo PASS
