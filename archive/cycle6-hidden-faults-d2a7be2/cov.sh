read k t m s <<<"$1"; mkdir -p /tmp/h/g/$k.$t; cd /tmp/h/g/$k.$t; mkdir w; cd w
GCOV_PREFIX=/tmp/h/g/$k.$t timeout 900 /tmp/h/c-src/p1673_probe $m /tmp/h/src/tests/p1738/source/$s 5000 >../o 2>&1; echo "$t rc=$?"
