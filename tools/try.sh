#!/bin/bash
# usage: try.sh good|changed name...
cd /home/user/r21; k=$1; shift; mkdir -p $k
for n in "$@"; do python3 tools/mk.py $k src/$k/$n.src && python3 tools/selfcheck.py $k/$n.nl; done
