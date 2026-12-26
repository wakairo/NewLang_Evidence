f=$1; t=$(mktemp -d)
for k in O N; do c=${!k}
 if grep -q '^export(c)' $f; then timeout 60 $c --emit-c-library $t/x$k $f >$t/$k 2>&1; r=$?
 else timeout 60 $c --check $f >$t/$k 2>&1; r=$?; echo "check $r" >>$t/$k.r; if [ $r = 0 ]; then timeout 60 $c --emit-c17-to $t/x$k.c $f >>$t/$k 2>&1; r=$?; fi; fi
 echo "$r" >>$t/$k.r; done
sed -i "s|$t/x[ON]||g" $t/O $t/N; for k in O N; do [ -f $t/x$k.c ] && sed -i 's/sources sha256:[0-9a-f]*//' $t/x$k.c; [ -f $t/x$k.c ] || : >$t/x$k.c; done
c=same; cmp -s $t/xO.c $t/xN.c || c=CDIFF; m=same; cmp -s $t/O $t/N || m=MSG
echo "$f|$(tr '\n' ' ' <$t/O.r)|$(tr '\n' ' ' <$t/N.r)|$m|$c|$(grep -m1 error $t/O | sed 's/^.*\.nl://' | cut -c1-130)|$(grep -m1 error $t/N | sed 's/^.*\.nl://'| cut -c1-130)"
rm -r $t
