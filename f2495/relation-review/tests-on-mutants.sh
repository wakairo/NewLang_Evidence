#!/bin/bash
k=$1; t=$2; timeout 200 python3 -B tests/$t.py $([ $k = base ] && echo /tmp/bb4/newlangc || echo /tmp/mut-$k) gcc-14 address >/tmp/w/t-$k-${t//\//_}.log 2>&1; echo "$k $t $?"
