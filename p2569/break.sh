# name file old new
set -e; cd /tmp/b/sab; cp $2 /tmp/b/sab/keep.c
python3 - "$2" "$3" "$4" <<'P'
import sys; s=open(sys.argv[1]).read(); assert s.count(sys.argv[2])==1,(s.count(sys.argv[2])); open(sys.argv[1],'w').write(s.replace(sys.argv[2],sys.argv[3]))
P
ninja -C bld newlangc | tail -1; cp bld/newlangc $1.bin; cp keep.c $2
echo "== $1"; python3 /tmp/w/f69/fuzz.py /tmp/b/sab/$1.bin 0 3000 2>&1 | grep -E "^[0-9]+ (UNSOUND|NO C|accepted)"; python3 /tmp/w/p17/bad.py /tmp/b/sab/$1.bin | grep -c "!!" || true
