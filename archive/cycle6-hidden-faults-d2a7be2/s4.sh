read k t m s <<<"$1"; d=$(mktemp -d); cd $d
timeout 900 /tmp/h/a-$2/p1673_probe $m /tmp/h/src/tests/p1738/source/$s 5000 >o 2>&1; rc=$?
echo "$2 $k $t rc=$rc $(grep -m1 -oE 'LeakSanitizer|AddressSanitizer: [a-z-]+|SUMMARY.*' o) $(tail -1 o|cut -c1-100)"
