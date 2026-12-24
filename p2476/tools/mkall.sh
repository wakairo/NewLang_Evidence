. /tmp/env.sh
ninja -C /tmp/b-p2476 newlangc 2>&1 | grep -E "error|warning|executable"
[ -d /tmp/cs ] || cp -r /home/user/supp /tmp/cs
rm -rf /tmp/ps; mkdir -p /tmp/ps; cp -r /home/user/p2476/src /home/user/p2476/include /tmp/ps/
(cd /tmp/ps && patch -s -p1 < /tmp/fb/cycle7/track-p/fallback-comparison/compare.patch)
(cd /tmp/ps && find . -type f ! -name '*.orig' | while read f; do cmp -s $f /tmp/cs/$f || cp $f /tmp/cs/$f; done)
[ -f /tmp/b-cs/build.ninja ] || cmake -G Ninja -S /tmp/cs -B /tmp/b-cs -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Debug >/dev/null
ninja -C /tmp/b-cs newlangc 2>&1 | grep -E "error|executable"
