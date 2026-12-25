#!/bin/bash
# mklib.sh COMPILER SRC OUT.c OUT.h [FAULT]: a C library, with one guard of its boundary taken away
"$1" --emit-c-library "${3%.c}" "$2" || exit
[ "${3%.c}.h" = "$4" ] || mv "${3%.c}.h" "$4"
case "$5" in
"") ;;
1) perl -0pi -e 's/    if \(!nl_a\d+\)\n        nl_refuse\(.*?\);\n//g' "$3";;
2) sed -i 's|if (count > PTRDIFF_MAX / size)|if (0)|' "$3";;
2wrap) sed -i 's|if (count > PTRDIFF_MAX / size)|if (count * size > PTRDIFF_MAX)|' "$3";;
2one) sed -i 's|if (count > PTRDIFF_MAX / size)|if (count > PTRDIFF_MAX / size + 1)|' "$3";;
3) sed -i 's|if (count \* size > UINTPTR_MAX - first)|if (0)|' "$3";;
3end) sed -i 's|if (count \* size > UINTPTR_MAX - first)|if (count * size > 0 \&\& count * size - 1 > UINTPTR_MAX - first)|' "$3";;
4) sed -i 's|if (a_start < b_end|if (0 \&\& a_start < b_end|' "$3";;
4touch) sed -i 's|a_start < b_end && b_start < a_end|a_start <= b_end \&\& b_start <= a_end|' "$3";;
4empty) sed -i 's| && a_start < a_end && b_start < b_end||' "$3";;
5) sed -i 's|if (count && first % alignment)|if (0)|' "$3";;
5empty) sed -i 's|if (count && first % alignment)|if (first % alignment)|' "$3";;
null) sed -i 's|nl_a\([0-9]*\) ? nl_n\1 : 0|nl_n\1|' "$3";;
esac
