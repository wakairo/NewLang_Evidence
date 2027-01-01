b() { /opt/grade/grade.py $1 /work/$2 /work/empty.json /tmp/r.json /tmp/b-$2 >/dev/null; }
r() { echo "$1: $(echo $3 | tr ';' ' ' | xargs | /tmp/b-$2/sanitized 2>/tmp/err | tr '\n' ';') exit ${PIPESTATUS[0]} $(grep -cE 'live|violation' /tmp/err)"; }
b c c-1.c; b pank pank-1.nl; b c c-2.c; b pank pank-2.nl
for x in c-1.c pank-1.nl c-2.c pank-2.nl; do echo "== $x"
r "A failed SNAPSHOT after failed REOPEN, then STATE" $x "7 1 0 10 1 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 3 0 0 0 0 0; 12 2 0 1 0 0; 1 20 30 2 0 0; 3 0 0 0 0 0"
r "B failed REOPEN, DISPOSE, all-replay COMMIT, STATE" $x "9 7 5 0 10 1 0; 8 0 0 0 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 7 5 0 10 1 0; 5 0 0 0 0 0; 8 0 0 0 0 0; 3 0 0 0 0 0; 9 5 0 0 0 0"
r "C RECEIPT after failed REOPEN, then RECOVER" $x "7 7 5 0 10 1 0; 8 0 0 0 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 9 5 0 0 0 0; 10 0 0 0 0 0; 9 5 0 0 0 0"
r "D zero id at exhausted serial" $x "3 17 18446744073709551615 0 0 0 0; 7 0 1 2 3 0; 8 0 0 0 0 0"
r "E key out of range, no generation" $x "1 2 0 4294967296 0 0 0"
r "F publish after failed REOPEN, STATE(1)" $x "5 1 0 10 1 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 1 20 30 2 0 0; 3 1 0 0 0 0"
r "G failed REOPEN, DISPOSE, COMMIT of a new id, INTERVAL 0 and 1" $x "9 1 0 10 1 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 5 0 0 0 0 0; 7 5 20 30 2 0; 8 0 0 0 0 0; 4 0 0 0 0 0; 4 0 1 0 0 0; 2 0 5 0 0 0"
r "H same without DISPOSE" $x "8 1 0 10 1 0 0; 12 5 0 1 0 0; 14 0 0 0 0 0; 7 5 20 30 2 0; 8 0 0 0 0 0; 4 0 0 0 0 0; 4 0 1 0 0 0; 2 0 5 0 0 0"
done
