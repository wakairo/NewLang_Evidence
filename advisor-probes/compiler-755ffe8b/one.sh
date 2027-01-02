f=$1; o="$f"
for s in 5b1a13b0 f0115b33 755ffe8b; do n=/tmp/b-$s/newlangc; t=$(mktemp -d)
timeout 20 $n --check "$f" 2>$t/e >/dev/null; a=$?; timeout 20 $n --emit-c17-to $t/o.c "$f" >/dev/null 2>$t/e2; b=$?
d=$(grep -ohE '[A-Z][A-Z0-9]*(-[A-Z0-9]+)+' $t/e $t/e2 | head -1); o="$o $a/$b${d:+[$d]}"; rm -r $t; done; echo "$o"
