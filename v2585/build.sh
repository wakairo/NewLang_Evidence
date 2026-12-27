#!/bin/sh
# 候補のコンパイラを、依存の無い1つのファイルに組み立てる：build.sh NEWLANG_COMPILER_CLONE COMMIT OUT（箱 pank-b は v2568/b/README.md）
set -e
t=$(mktemp -d); chmod 777 "$t"; git -C "$1" archive "$2" | tar -x -C "$t"
docker run --rm --network none -v "$t":/s pank-b sh -c 'cmake -S /s -B /tmp/b -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DCMAKE_CXX_COMPILER=g++-14 -DCMAKE_EXE_LINKER_FLAGS="-static -s" >/dev/null && cmake --build /tmp/b -j"$(nproc)" --target newlangc >/tmp/log 2>&1 || { tail -20 /tmp/log; exit 1; }; cp /tmp/b/newlangc /s/newlangc-out'
cp "$t/newlangc-out" "$3"
