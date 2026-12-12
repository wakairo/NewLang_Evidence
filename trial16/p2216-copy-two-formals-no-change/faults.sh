#!/usr/bin/env bash
set -eu -o pipefail
cd "$(dirname "$0")"
b="$1"
out="raw/$b-faults"
mkdir "$out"
exec >"$out/run.log" 2>&1
set -x
"$b/p733_driver_test" reject first/{nominal,escape}*.nl
for case in formal0-same-mode-tail formal1-same-limit-return formal0-different-limit-tail formal1-different-mode-return; do
  "$b/p2119_owned" rollback "first/$case.nl"
  "$b/p733_driver_test" oom "first/$case.nl"
done
ctest --test-dir "$b" -R '^p2155_' --output-on-failure -j2 --output-junit "$PWD/$out/regression.xml"
echo PASS
