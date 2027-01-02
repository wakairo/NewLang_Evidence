#!/bin/sh
# run.sh NEWLANGC : check route.nl, make its C and run it under ASan and UBSan next to the model in test.c
set -eu; cd "$(dirname "$0")"; d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
"$1" --emit-c-library "$d/route" route.nl --c-header host.h
gcc-14 -std=c17 -O1 -g -Wall -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=free -I. -I"$d" test.c "$d"/route*.c -o "$d/t" && "$d/t"
