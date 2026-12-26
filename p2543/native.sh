i=0; while read f; do /home/user/w/x_b/newlangc $f > /tmp/nn.c || echo EMIT $f
for c in gcc-14 clang; do $c -std=c17 -O1 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-sanitize-recover=all /tmp/nn.c -o /tmp/nn || { echo CC $f; continue; }; timeout 5 /tmp/nn >/dev/null 2>&1; r=$?; [ $r = 0 ] || echo "$c RUN$r $f"; done; done < /tmp/new.txt
