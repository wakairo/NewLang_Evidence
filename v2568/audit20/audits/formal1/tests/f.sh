#!/bin/bash
# f.sh X|fixed/X [N]
cd /home/user/aud/formal1/tmp; x=${1#fixed/}; e=./drv_${1//\//_}; o=; [ $x = C ] && o=-DLIM
gcc-14 -g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all $o -I../$1 -include /dev/null -o $e drv.c && ASAN_OPTIONS=detect_leaks=1 python3 fuzz.py $x $e ${2:-20000}
