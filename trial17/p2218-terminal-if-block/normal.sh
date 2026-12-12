set -euo pipefail
cd "$(dirname "$0")"
set -x
cmake -S source -B build -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON >final/normal-configure.log 2>&1
cmake --build build -j4 >final/normal-build.log 2>&1
ctest --test-dir build --show-only=json-v1 > final/normal-inventory.json
ctest --test-dir build -j5 --output-on-failure --output-junit "$PWD/final/normal.xml" > final/normal.log 2>&1
tail -6 final/normal.log
