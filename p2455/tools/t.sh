# usage: t name 'source'; NC=compiler
t(){ printf '%s' "$2" > $1.nl; printf '%-14s ' $1; $NC $1.nl >$1.c 2>$1.err; r=$?; if [ $r = 0 ]; then gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 $1.c -o $1.x && ./$1.x && echo OK native; else head -c 220 $1.err|head -2|tr '\n' ' '; echo; fi; }
