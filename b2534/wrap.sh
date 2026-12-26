#!/bin/sh
f=$(mktemp /tmp/w/t2525/XXXXXXXX)
s=$(date +%s%N)
NLM=${NLMODE:-2} NLM_OUT=$f /tmp/w/cb/newlangc "$@"; c=$?
echo "$(( ($(date +%s%N)-s)/1000000 ))" >> $f
exit $c
