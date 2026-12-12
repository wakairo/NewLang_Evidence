#!/usr/bin/env bash
set -eu -o pipefail
cd "$(dirname "$0")"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
for name in address undefined; do
  CC=clang cmake -S source -B "$name" -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_SANITIZER="$name" > "raw/$name.configure.log" 2>&1
  cmake --build "$name" -j3 --target newlangc p2155_owned p2119_owned p2155_places p733_driver_test >"raw/$name.build.log" 2>&1
  python3 gate.py "$name" "$name-gate" > "raw/$name.gate.log" 2>&1
  bash faults.sh "$name"
  tail -n5 "raw/$name-faults/run.log"
  df -h .
done
