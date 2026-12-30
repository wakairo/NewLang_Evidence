#!/bin/bash
set -euo pipefail
source=$1
built=$2
program=$3
binary=$4
gcc-14 -std=c17 -Wall -Wextra -Werror -O0 -g \
    -I"$source/src" -I"$source/include" -I"$source" "$program" -L"$built" \
    -lnewlang_semantic -lnewlang_parser -lnewlang_lexer -lnewlang_checked \
    -lnewlang_syntax -lnewlang_source -lnewlang_diagnostic -o "$binary"
