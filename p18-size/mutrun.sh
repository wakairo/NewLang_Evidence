#!/bin/bash
# mutrun.sh N : F's 168 pairs, without and with the check, key item N removed
n=$1; d=/tmp/p18/mw/$n; mkdir -p $d
printf '#!/bin/bash\nXF=%s XC=0 exec /tmp/p18/nl_m "$@"\n' $n > $d/n; printf '#!/bin/bash\nXF=%s XC=0 NEWLANG_ANSWERS=check exec /tmp/p18/nl_m "$@"\n' $n > $d/c; chmod +x $d/n $d/c
r=""
for k in n c; do for t in f2570/reuse.py f2585/alias.py; do r="$r $(python3 f/$t $d/$k 2>&1 | tail -1 | grep -o '食い違い [0-9]*' | cut -d' ' -f2)"; done; done
echo "$n$r"
