#!/bin/sh
# Does this machine run the attached compiler? Sends nothing. Prints everything that is asked for.
exec 2>&1
here=$(cd "$(dirname "$0")" && pwd)
w=$(mktemp -d) && cp "$here"/* "$w" && cd "$w" || { echo "STEP 0 copy: FAILED"; exit 1; }
chmod +x pankc
echo "== machine"; uname -srm; nproc; grep MemAvailable /proc/meminfo; date -u
sha256sum pankc
echo "== 1 compiler starts"; ./pankc --version; echo "exit $?"
echo "== 2 a correct program is accepted"; ./pankc --check good.nl; echo "exit $?"
echo "== 3 a wrong program is refused"; ./pankc --check bad.nl; echo "exit $?"
echo "== 4 C is written"; ./pankc --emit-c-library good good.nl; echo "exit $?"; sha256sum good.c good.h
echo "== 5 a longer program"; a=$(date +%s%N); ./pankc --emit-c-library port long.nl; echo "exit $?"; b=$(date +%s%N)
echo "milliseconds $(( (b - a) / 1000000 ))"; sha256sum port.c
echo "== 6 C compilers (the generated C refuses GCC older than 14.2)"
found=
for c in gcc gcc-14 gcc-15 gcc-16 clang clang-16 clang-17 clang-18 clang-19 clang-20; do
  command -v $c >/dev/null 2>&1 || continue
  found="$found $c"; $c --version 2>&1 | head -1
  for f in "-O2" "-g -fsanitize=address,undefined"; do
    rm -f t; echo "$c $f:"; $c -std=gnu17 $f -I. main.c good.c -o t 2>err.txt && ./t || { echo FAILED; grep -m2 error err.txt; }
  done
done
echo "found:${found:- none}"
echo "== 6b only to see that a C compiler runs: version check removed, -O0"
sed 's/^#error .*//' good.c > loose.c
for c in $found; do rm -f t; $c -std=gnu17 -O0 -I. main.c loose.c -o t 2>err.txt && ./t || { echo "FAILED $c"; grep -m2 error err.txt; }; break; done
echo "== 7 network"
if command -v curl >/dev/null 2>&1; then curl -sI -m 8 https://github.com >/dev/null 2>&1 && echo reachable || echo "not reachable"; else echo "no curl"; fi
echo "== end"
