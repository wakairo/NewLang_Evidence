f=$1; o="$f"
for s in old mid new; do n=/tmp/$s/b/newlangc; t=$(mktemp -d)
timeout 15 $n --check "$f" 2>$t/e >/dev/null; a=$?; timeout 15 $n --emit-c17-to $t/o.c "$f" >/dev/null 2>$t/e2; b=$?
d=$(grep -ohE '[A-Z][A-Z0-9]*(-[A-Z0-9]+)+' $t/e $t/e2 | head -1); o="$o $a/$b${d:+[$d]}"; rm -r $t; done; echo "$o"
