#!/bin/sh
# For the maintainer: put one Compiler commit in the kit.  ./vendor.sh COMPILER_CHECKOUT COMMIT
set -eu
here=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
rev=$(git -C "$1" rev-parse "$2^{commit}")
git -C "$1" archive "$rev" | tar x -C "$t"
CC=gcc-14 CXX=g++-14 cmake -S "$t" -B "$t/b" -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Release > /dev/null
cmake -DROOT="$t" -DOUTPUT="$t/include/newlang_source_identity.h" -P "$t/cmake/source_identity.cmake"
{ grep '^C_DEFINES' "$t/b/CMakeFiles/newlangc.dir/flags.make" | cut -d= -f2-; grep '^C_FLAGS' "$t/b/CMakeFiles/newlangc.dir/flags.make" | cut -d= -f2-; echo -Iinclude; } | tr '\n' ' ' > "$t/flags"
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C "$t" -c src include flags | gzip -n9 > "$here/pank/pank-source.tar.gz"
cp "$t/docs/reference/NewLang_v0_spec.md" "$here/pank/SPEC.md"
echo "$rev" > "$here/pank/COMMIT"
echo "$rev"
