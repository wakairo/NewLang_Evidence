id=$1; j=$2; . /tmp/w/env.sh
if [ $id != 0 ]; then python3 -I /tmp/w/mut.py $id && cmake --build build --parallel $j > /tmp/w/out/$id/build.log 2>&1; echo build=$?; git diff --stat | cat; fi
s=$(date +%s); python3 .github/ctest-shards/run.py all $j build /tmp/w/out/$id/ev > /tmp/w/out/$id/ctest.log 2>&1; echo ctest=$? $(( $(date +%s)-s ))s
s=$(date +%s); python3 ci/minimum/run.py GCC build --extras-only --workers $j > /tmp/w/out/$id/extra.log 2>&1; echo extra=$? $(( $(date +%s)-s ))s
