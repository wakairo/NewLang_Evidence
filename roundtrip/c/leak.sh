#!/bin/bash
# The tests switch the leak check off, so run the regression case with it on.
cd /home/user/w; f=text-utils/hexdump-parse.c
for v in fixed pank_a pank_b bad fixed; do cp /home/user/rt/src/$v.c ul87/$f; ninja -C ul87-s hexdump >/dev/null
 for e in '1/1 "%3_c_L[red:A@0-2] " "\n"' '"%07.7_Ax\n"' '16/1 "%02x_L[red@0-7,!green:0x61@8-11]"' '4/1 "%_c_L[nosuch]"'; do
 o=$(printf AAAdefghijklmnop | ASAN_OPTIONS=detect_leaks=1 ./ul87-s/hexdump --color=always -e "$e" 2>&1); echo "$v | $e | exit $? | $(echo "$o" | md5sum | cut -c1-8) $(echo "$o" | grep -oE 'SUMMARY.*')"; done; done
cp swap/87/fixed.c ul87/$f; ninja -C ul87-s hexdump >/dev/null
