. /tmp/w/env.sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_SANITIZER=none -DCMAKE_PROJECT_INCLUDE=$PWD/cmake/independent-r-tests-hook.cmake > /tmp/w/cfg.log 2>&1 || { tail /tmp/w/cfg.log; exit 1; }
time cmake --build build --parallel 4 > /tmp/w/build.log 2>&1; echo build=$?
