# case.sh ID JOBS : fresh copy of the built tree, seen at the same path
id=$1; mkdir -p /tmp/w/out/$id; chown ciu /tmp/w/out /tmp/w/out/$id
cp -a /tmp/w/pristine /tmp/w/c$id
unshare -m bash -c "mount --bind /tmp/w/c$id /tmp/w/tree && exec su ciu -s /bin/bash -- /tmp/w/inner.sh $id $2" > /tmp/w/out/$id/run.txt 2>&1
rm -rf /tmp/w/c$id; echo "== $id"; cat /tmp/w/out/$id/run.txt
