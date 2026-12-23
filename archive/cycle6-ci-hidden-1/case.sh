#!/bin/bash
# case.sh ID : run T's GCC candidate against fault ID in a private copy of the build
id=$1; u=/tmp/hf/ov/$id; rm -rf $u; mkdir -p $u/u $u/w
unshare -m bash -c "
mount -t tmpfs tmpfs $u && mkdir -p $u/u $u/w && mount -t overlay overlay -o lowerdir=/tmp/hf/hb,upperdir=$u/u,workdir=$u/w /tmp/hf/hb || exit 99
export PATH=/tmp/bin14:\$PATH; [ $id = 0 ] || export CHF=$id; cd /tmp/hf/tree
python3 /tmp/hf/cand.py" > /tmp/hf/out-$id.txt 2>&1
echo "$id $(grep -aE '^RESULT' /tmp/hf/out-$id.txt)"
