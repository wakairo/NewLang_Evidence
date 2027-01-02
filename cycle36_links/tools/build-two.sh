. /home/user/w/env96.sh
set -e
cd /home/user/w/d18/s3r && { ninja newlangc > /tmp/v36/log 2>&1 || { grep -E "error" /tmp/v36/log | head; exit 1; }; }; cp newlangc /tmp/v36/b
cd /home/user/w/wt_nb && git checkout -q -- src include && git clean -fdq src
( cd ../wt_s3 && git add -N src && git diff 5c39e197 -- src include ) | git apply
patch -s -p1 < "$(find /home/user/w/d18/ev -name 'no-bodies-stage3.patch' | head -1)"
cd /home/user/w/d18/nb && { ninja newlangc > /tmp/v36/log 2>&1 || { grep -E "error" /tmp/v36/log | head; exit 1; }; }; cp newlangc /tmp/v36/nb
