python3 -c "
import sys;sys.argv=['x'];exec(open('mutantsc.py').read().split('link=')[0]);print('\n'.join(m))" | { i=0; while read n; do echo "$i $n: $(python3 ../../wt_c20/tests/p2596/told.py /tmp/mutc/$i/newlangc 2>&1 | grep -E 'exit|expected|Error' | sed 's/: exit \([0-9-]*\), not \(.*\)/ [\1≠\2]/' | tr '\n' ';' | cut -c1-260)"; i=$((i+1)); done; }
