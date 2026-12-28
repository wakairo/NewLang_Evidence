#!/bin/bash
# show.sh DIR input [cap]
cd /home/user/aud/static1; d=$1; shift; o=tmp/show_${d//\//_}
gcc -std=c17 -g -fsanitize=address,undefined -I$d $d/shelf.c tmp/show.c -o $o && $o "$@" 2>&1 | grep -E 'code|ERROR|runtime|#[01] ' | head -8
