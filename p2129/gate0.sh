#!/usr/bin/env bash
set -euo pipefail
record=$(realpath ../../../../../stage-54cb1bc8/run-recorded.sh)
cmake=$(realpath ../../../../../../p1863-repair-af098e9f/tools/cmake/data/bin/cmake)
scratch=$(mktemp -d /dev/shm/p2129-gate0.XXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
ev="$PWD/raw/gate0-measurement"
mkdir -- "$ev" "$scratch/source"
git -C ../source archive 39e0c1324ac6527f94c5d94bf15ed8d8c8fc4a24 CMakeLists.txt cmake include src tests | tar -x -C "$scratch/source"
bash "$record" "$ev/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc
bash "$record" "$ev/build" "$cmake" --build "$scratch/build" --parallel 4 --target newlangc
bash "$record" "$ev/compiler-digest" sha256sum "$scratch/build/newlangc"
for input in controls/*.nl; do
  name=$(basename "$input" .nl)
  prefix="$ev/$name"
  bash "$record" "$prefix.check" "$scratch/build/newlangc" --check "$input" || true
  bash "$record" "$prefix.c17" "$scratch/build/newlangc" "$input" || true
  if [[ $(<"$prefix.c17.status") == 0 ]]; then
    for opt in 0 2; do
      bash "$record" "$prefix.gcc-o$opt" /usr/bin/gcc -std=c17 -Wall -Wextra -Werror -pedantic-errors "-O$opt" -x c "$prefix.c17.stdout" -o "$scratch/native"
      bash "$record" "$prefix.native-o$opt" "$scratch/native"
    done
  else
    printf 'existing complete output\n' > "$scratch/existing.c"
    stat -c '%i %s %y %z' "$scratch/existing.c" > "$prefix.output.before"
    bash "$record" "$prefix.named" "$scratch/build/newlangc" --emit-c17-to "$scratch/existing.c" "$input" || true
    stat -c '%i %s %y %z' "$scratch/existing.c" > "$prefix.output.after"
    bash "$record" "$prefix.absent" "$scratch/build/newlangc" --emit-c17-to "$scratch/absent.c" "$input" || true
    cmp "$prefix.output.before" "$prefix.output.after"
    cmp <(printf 'existing complete output\n') "$scratch/existing.c"
    test ! -e "$scratch/absent.c"
    test ! -s "$prefix.c17.stdout"
    test ! -s "$prefix.named.stdout"
    test ! -s "$prefix.absent.stdout"
    printf 'empty stdout, existing named output and its identity preserved, absent path uncreated\n' > "$prefix.no-clobber"
  fi
  printf '%s CHECK=%s C17=%s\n' "$name" "$(<"$prefix.check.status")" "$(<"$prefix.c17.status")"
  head -1 "$prefix.check.stderr"
done
sha256sum "$ev/"* > "$ev.sha256"
