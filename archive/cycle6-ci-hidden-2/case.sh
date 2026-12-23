id=$1; s=$2; u=/tmp/h2/ov/$s-$id; mkdir -p $u
unshare -m bash -c "mount -t tmpfs tmpfs $u && mkdir -p $u/u $u/w && mount -t overlay overlay -o lowerdir=/tmp/h2/hb,upperdir=$u/u,workdir=$u/w /tmp/h2/hb || exit 99; export PATH=/tmp/bin14:\$PATH; [ $id = 0 ] || export CHF=$id; cd /tmp/h2/tree; python3 /tmp/h2/$s.py" > /tmp/h2/$s-$id.txt 2>&1
echo "$id $(grep -aE '^RESULT' /tmp/h2/$s-$id.txt)"
