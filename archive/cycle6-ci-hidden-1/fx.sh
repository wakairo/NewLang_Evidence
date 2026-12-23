id=$1; pat=$2; u=/tmp/hf/ov/x$id; mkdir -p $u
unshare -m bash -c "mount -t tmpfs tmpfs $u && mkdir -p $u/u $u/w && mount -t overlay overlay -o lowerdir=/tmp/hf/hb,upperdir=$u/u,workdir=$u/w /tmp/hf/hb || exit 99; export PATH=/tmp/bin14:\$PATH CHF=$id; ctest --test-dir /tmp/hf/hb -j2 -R '$pat' | grep -aE '\*\*\*|tests passed' | cut -c1-120 | sed 's/^/$id /'"
