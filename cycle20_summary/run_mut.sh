i=0; python3 -c "
import sys;sys.argv=['x'];exec(open('mutants.py').read().split('link=')[0]);print('\n'.join(m))" | while read n; do
 echo "== $n"; python3 -I ../audit96.py /tmp/mut/$i/newlangc /tmp/mu.txt /tmp/mut/$i.out | grep -E "^(wrong|open|bad)" | cut -c1-330; python3 record_check.py /tmp/mut/$i/newlangc /tmp/rec | sed -n 2p | cut -c1-120; i=$((i+1)); done
