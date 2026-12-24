# sweep.sh OUT FILE : every allocation of the CHECK fails once, in both versions
export ASAN_OPTIONS=detect_leaks=1:exitcode=77; o=$1; f=$2
one() { "$1/$2" alloc $3 "$4" > "$1/a-$2-$3" 2>&1; echo "$3 rc=$? $(grep -E '^(CHECK|STATUS|RETRY|EMIT|END)' "$1/a-$2-$3" | tr '\n' ' ')"; }
export -f one
for v in good bad; do seq 1 501 | xargs -P2 -I{} bash -c "one $o $v {} $f" | sort -n > $o/sweep-$v.txt; done
