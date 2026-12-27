#!/bin/bash
# jsmn.sh NEWLANGC GCCS: makes the C of ../jsmn/spans.nl without the assert, with a front
# that calls the inner function (no copy, as in ../speed/ladder.sh), and runs jsmn.py on it.
cd "$(dirname "$0")"; W=$(mktemp -d); mkdir $W/base
sed -e "s#^cd .*#H=$PWD/../speed; cd \$H; J=\$H/../jsmn; W=$W#" -e '/^run()/,$d' ../speed/ladder.sh > $W/make.sh
bash $W/make.sh $1 && cp $W/spans-assume/* $W/base && python3 jsmn.py $W $2; rm -rf $W
