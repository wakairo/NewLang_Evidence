#!/usr/bin/env bash
set -euo pipefail
root=$PWD
record=$(realpath ../p2134-next-caller/run-recorded.sh)
source_tree=$1
qualification=$2
out="$root/raw/$3"
mkdir "$out"
build=$(tail -n 1 "$qualification/after/paths.txt")
fixture="$source_tree/tests/p2167/source/nested-change.nl"
# Reuse the earlier place-state validator with this specimen's three-member
# root and unary nested product. The semantic library is the final build.
sed -e 's/changed == 4 && original.fixed_field_count == 2/changed == 2 \&\& original.fixed_field_count == 3/' \
    -e 's/CHECK(descendants == 2);/CHECK(descendants == 1);/' \
    -e 's/coherent four-place Change/coherent three-place Change/' \
    "$source_tree/tests/p2155/places.c" > "$out/places.c"
libs=()
for lib in semantic checked parser diagnostic syntax lexer source; do
    libs+=("$build/libnewlang_$lib.a")
done
sha256sum "$out/places.c" "$fixture" "${libs[@]}" > "$out/inputs.sha256"
bash "$record" "$out/build" /usr/bin/gcc -std=c17 -O2 -Wall -Wextra \
    -Wpedantic -Werror -I "$source_tree/include" -I "$source_tree/src" \
    -I "$source_tree/tests/p2155" \
    -Wl,--wrap=nl_fixed_change "$out/places.c" "${libs[@]}" -o "$out/places"
bash "$record" "$out/measure" "$out/places" "$fixture"
cat "$out/measure.stdout"
rm -- "$out/places"
