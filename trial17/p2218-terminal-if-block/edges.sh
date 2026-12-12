set -euo pipefail
cd "$(dirname "$0")"
b=$1
shift
cc -O2 -std=c17 -Wall -Wextra -Wpedantic -Werror -Isource/include -Isource/tests/support owned-edges.c -o edges -L"$b" -lnewlang_parser -lnewlang_semantic -lnewlang_parser -lnewlang_lexer -lnewlang_diagnostic -lnewlang_checked -lnewlang_syntax -lnewlang_source
./edges first/{then,else}*.nl
