#!/bin/bash
# 使い方: build.sh DIR。DIR に curl-X と fix-X を開いておく。通信で確かめる4件の版だけを組み立てる
cd "$1" || exit; export ASAN_OPTIONS=detect_leaks=0
for d in {curl,fix}-{7.54.1,7.28.0,7.39.0,8.22.0}; do
  (cd $d && CC=gcc-14 CFLAGS="-g -O1 -fsanitize=address -w -std=gnu11 -fpermissive" ./configure --disable-shared --enable-static --without-ssl --without-zlib --disable-ldap \
    --without-libidn --without-libidn2 --without-libpsl --without-brotli --without-zstd --without-nghttp2 --without-librtmp --without-libssh2 && make -j4 -C lib && make -j4 -C src) >$d.log 2>&1
  ls $d/src/curl
done
