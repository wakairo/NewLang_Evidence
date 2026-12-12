set -euo pipefail
cd "$(dirname "$0")"
set -x
{
  git -C source show -s --format="%H %T %P" HEAD
  sha256sum build/{newlangc,p718_public_probe,p733_driver_test,p2119_owned,p694_fault_test,p1304_cli_oom}
  gcc --version; clang --version; clang-format --version; cmake --version
} >final/bin.txt
CLANG_FORMAT=clang-format bash source/scripts/check-format.sh > final/format.log 2>&1
echo 'clang-format pass' >> final/format.log
python3 measure.py build final > final/measure.log 2>&1
python3 -B native.py final >final/native.log 2>&1
python3 named-oom.py "$PWD" >final/named.log 2>&1
build/p733_driver_test reject first/{wrong-type,loan-exit}.nl
for case in else-deep-27 then-deep-29 else-unrendered-29 then-unrendered-27; do
  build/p2119_owned rollback "first/$case.nl"
  build/p733_driver_test oom "first/$case.nl"
done
echo PASS
