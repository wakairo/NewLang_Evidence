#!/bin/bash
# 使い方: curl.sh newlangc curl-8.24.0のソース 作業場所   元のCと、3つをPankに替えた物で、上流の試験を流す
set -e; here=$(cd "$(dirname "$0")" && pwd); nl=$1 src=$2 w=$3; mkdir -p "$w"
T=$(cd "$src/tests/data" && grep -lE '^ws$|WebSockets|-F |multipart|formdata|MIME|--limit-rate|PAUSE|pause' test[0-9]* | sed 's/test//' | sort -n | tr '\n' ' ')
for v in c pank; do
 rm -rf "$w/$v" "$w/b-$v"; cp -r "$src" "$w/$v"
 if [ $v = pank ]; then
  for n in ws mime pause; do cp "$here/${n}_p.h" "$w/$v/lib"; "$nl" --emit-c-library "$w/$v/lib/${n}_core" "$here/${n}_core.nl" --c-header ${n}_p.h; done
  python3 -I "$here/product.py" "$w/$v"
 fi
 # 上流は、単体試験用の libcurl を1つのCにまとめて組み立てる。生成物どうしの名前がぶつかるので、両方で切る
 sed -i "s/curlu PROPERTIES UNITY_BUILD ON/curlu PROPERTIES UNITY_BUILD OFF/" "$w/$v/lib/CMakeLists.txt"
 cmake -S "$w/$v" -B "$w/b-$v" -G Ninja -DCMAKE_C_COMPILER=gcc-14 -DCMAKE_BUILD_TYPE=Debug -DCMAKE_UNITY_BUILD=OFF -DENABLE_DEBUG=ON -DCURL_ENABLE_SSL=OFF -DCURL_USE_LIBPSL=OFF -DUSE_NGHTTP2=OFF -DCURL_ZLIB=OFF -DCURL_BROTLI=OFF -DCURL_ZSTD=OFF -DUSE_LIBIDN2=OFF -DCURL_USE_LIBSSH2=OFF -DCURL_DISABLE_LDAP=ON -DBUILD_SHARED_LIBS=OFF -DBUILD_TESTING=ON -DBUILD_LIBCURL_DOCS=OFF -DBUILD_MISC_DOCS=OFF -DENABLE_CURL_MANUAL=OFF -DCMAKE_C_FLAGS="-fsanitize=address,undefined ${COV:+--coverage}" >"$w/$v.cmake" 2>&1 || { tail -20 "$w/$v.cmake"; exit 1; }
 ninja -C "$w/b-$v" all testdeps >"$w/$v.log" 2>&1 || { grep -m9 -E 'error|FAILED' "$w/$v.log"; exit 1; }
 echo "$v 警告 $(grep -c 'warning:' "$w/$v.log" || true)"
 (cd "$w/b-$v/tests" && ASAN_OPTIONS=detect_leaks=0 perl "$w/$v/tests/runtests.pl" -a -n -j4 $T >"$w/$v.tests" 2>&1) || true
 grep -E '^TESTDONE|^TESTFAIL|^IGNORED' "$w/$v.tests" || tail -5 "$w/$v.tests"
done
