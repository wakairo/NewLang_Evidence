#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2297-required-lower/fragment-probe
test "$(git rev-parse HEAD^{tree})" = 32780867bc660c5b1fed146f55d7351cb23f7d77
/usr/bin/gcc -std=c17 -Wall -Wextra -Werror -pedantic -O2 -Isrc -Iinclude -Itests/support \
    "$out/inspect.c" ../build/libnewlang_semantic.a ../build/libnewlang_parser.a \
    ../build/libnewlang_lexer.a ../build/libnewlang_checked.a ../build/libnewlang_syntax.a \
    ../build/libnewlang_source.a ../build/libnewlang_diagnostic.a -o "$out/inspect"
sha256sum "$out/inspect" > "$out/inspect.sha256.txt"
python3 -B "$out/run.py"
