N=$1
while IFS= read -r t; do echo "$t" > q.nl; o=$($N q.nl 2>e >q.c); r=$?; if [ $r = 0 ]; then gcc-14 -std=c17 -O1 -Wall -Wextra -Werror q.c -o q 2>/dev/null && ./q >/dev/null 2>&1; r="ok run=$?"; else r="$r $(grep -o '\[[A-Z0-9-]*\]' e | head -1)"; fi; echo "$r | $t" | cut -c1-230; done < $2
