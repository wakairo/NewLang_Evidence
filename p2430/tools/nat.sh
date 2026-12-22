# nat.sh BIN files: strict native with UBSan
B=$1; shift
for f in "$@"; do $B $f > /tmp/w/z.c 2>/tmp/w/z.e || { echo "C17 $(basename $f) $(head -1 /tmp/w/z.e|cut -c1-120)"; continue; }; gcc -std=c17 -Wall -Wextra -Werror -pedantic-errors -fsanitize=undefined -fno-sanitize-recover=all /tmp/w/z.c -o /tmp/w/z.x 2>/tmp/w/z.e || { echo "CC $(basename $f) $(grep -m1 error /tmp/w/z.e)"; continue; }; /tmp/w/z.x 2>/dev/null; r=$?; [ $r = 0 ] || echo "RUN $(basename $f) $r"; done
