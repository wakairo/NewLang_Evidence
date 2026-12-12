set -eu -o pipefail
cd "$(dirname "$0")"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
mkdir -p final/named-full
for mode in build address undefined; do
 for case in then-unrendered-27 else-unrendered-29; do
  dest=final/named-full/$mode-$case
  rc=0
  "$mode/p694_fault_test" "first/$case.nl" "$dest.c" >"$dest.stdout" 2>"$dest.stderr" || rc=$?
  echo "$rc" > "$dest.status"
  test "$rc" = 0
  ! grep -Eq 'AddressSanitizer|LeakSanitizer|runtime error:' "$dest.stderr"
  cmp "$dest.c" "final/measure/$case/stdout.stdout"
  echo "$mode $case"
  cat "$dest.stdout"
 done
done
