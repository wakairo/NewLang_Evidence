b() { /opt/grade/grade.py $1 /work/$2 /work/empty.json /tmp/r.json /tmp/b-$2 >/dev/null; }
r() { echo "$1: $(echo $3 | tr ';' ' ' | xargs | /tmp/b-$2/sanitized 2>/tmp/err | tr '\n' ';') exit ${PIPESTATUS[0]}"; }
b c c-1.c; b pank pank-1.nl; b c c-2.c; b pank pank-2.nl
for x in c-1.c pank-1.nl c-2.c pank-2.nl; do echo "== $x"
r "R0 control: REOPEN succeeds" $x "7 1 0 10 1 0 0; 14 0 0 0 0 0; 7 5 20 30 2 0; 8 0 0 0 0 0; 4 0 0 0 0 0; 4 0 1 0 0 0; 2 0 5 0 0 0"
r "R1 failed REOPEN, PUT, COMMIT, INTERVAL 0, 1" $x "8 1 0 10 1 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 7 5 20 30 2 0; 8 0 0 0 0 0; 4 0 0 0 0 0; 4 0 1 0 0 0; 2 0 5 0 0 0"
r "R2 committed 7, failed REOPEN, RECEIPT 5" $x "7 7 5 0 10 1 0; 8 0 0 0 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 9 5 0 0 0 0; 10 0 0 0 0 0; 9 5 0 0 0 0"
r "R3 failed REOPEN, PUT, COMMIT whose own read fails, COMMIT" $x "10 1 0 10 1 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 7 5 20 30 2 0; 12 5 0 1 0 0; 8 0 0 0 0 0; 8 0 0 0 0 0; 4 0 0 0 0 0; 4 0 1 0 0 0; 3 0 0 0 0 0"
r "R4 failed REOPEN, PUBLISH, INTERVAL" $x "6 1 0 10 1 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 1 20 30 2 0 0; 4 0 0 0 0 0; 4 0 1 0 0 0"
r "R5 failed REOPEN, PUT, COMMIT, second REOPEN, INTERVAL" $x "9 1 0 10 1 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 7 5 20 30 2 0; 8 0 0 0 0 0; 14 0 0 0 0 0; 4 0 0 0 0 0; 4 0 1 0 0 0; 4 0 2 0 0 0"
done
