k=$1; s=check; [ ${k:0:1} = 4 ] && s=assume; cd /home/user/a21; mkdir -p wk/$k
C=/tmp/pank-8df83439a403ee516c3917984af3ea309b626d8e
if [ $k = base ]; then A=""; else A="--base pank/base/depot.nl --base-contracts check --base-header pank/base/run.h $2"; fi
/usr/bin/env time -f "$k %es %MKB" true 2>/dev/null; S=$(date +%s)
python3 tool/b2568_assurance/assurance.py --contracts $s --commit 8df83439 --header pank/$k/run.h $A --out assur/pank-$k.json $C wk/$k pank/$k/depot.nl > assur/pank-$k.log 2>&1; echo "$k exit $? $(( $(date +%s)-S ))s"
python3 tool/b2568_assurance/brief.py assur/pank-$k.json > assur/pank-$k.txt
