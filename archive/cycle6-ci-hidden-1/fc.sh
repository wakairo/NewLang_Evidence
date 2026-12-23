id=$1; u=/tmp/hf/ov/f$id; mkdir -p $u
unshare -m bash -c "mount -t tmpfs tmpfs $u && mkdir -p $u/u $u/w && mount -t overlay overlay -o lowerdir=/tmp/hf/hb,upperdir=$u/u,workdir=$u/w /tmp/hf/hb || exit 99; export PATH=/tmp/bin14:\$PATH; python3 /tmp/hf/full.py $id"
