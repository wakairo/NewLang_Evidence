#!/bin/bash
# イメージの中身を作る。Dockerfile から呼ぶ。
set -e -o pipefail
export DEBIAN_FRONTEND=noninteractive CC=gcc-14 CXX=g++-14 ASAN_OPTIONS=detect_leaks=0 FORCE_UNSAFE_CONFIGURE=1
export PKG_CONFIG_PATH=/opt/pfx/lib/pkgconfig
J=$(nproc)
at() { git clone -q --filter=blob:none --no-checkout "$1" "$2"; git -C "$2" checkout -q "$3"; }
quiet() { "$@" > /tmp/log 2>&1 || { tail -40 /tmp/log; exit 1; }; }
case $1 in
packages)
  apt-get update -q
  quiet apt-get install -y gcc-14 g++-14 git make cmake python3-pip autoconf autoconf-archive zip unzip automake libtool autopoint gettext gperf bison flex ninja-build texinfo help2man rsync pkg-config gawk zstd wget lzip xz-utils bzip2 locales fonts-dejavu-core gtk-doc-tools python3-dev \
    libexpat1-dev libfreetype-dev libpng-dev libglib2.0-dev libharfbuzz-dev libfribidi-dev libcairo2-dev libxft-dev libthai-dev libgmp-dev libmpfr-dev libreadline-dev libjansson-dev libedit-dev libidn2-dev libpsl-dev libpcre2-dev libbz2-dev liblzma-dev libzstd-dev libarchive-dev libmicrohttpd-dev libcurl4-openssl-dev libjson-c-dev libxml2-dev libssl-dev uuid-dev
  quiet pip install --break-system-packages meson==1.13.1 pytest==9.1.1
  localedef -i en_US -f UTF-8 en_US.UTF-8
  git config --global --add safe.directory '*' ;;
libraries)
  for x in libmnl:86bfd82 libnftnl:e80b3cc; do
    at https://git.netfilter.org/${x%:*} /opt/src-${x%:*} ${x#*:}
    (cd /opt/src-${x%:*} && quiet autoreconf -fi && quiet ./configure --prefix=/opt/pfx && quiet make -j$J install)
  done
  echo /opt/pfx/lib > /etc/ld.so.conf.d/pfx.conf; ldconfig
  git clone -q https://git.savannah.gnu.org/git/gnulib.git /opt/gnulib
  for g in befc25970b8c90152deec264467ef633419a9393 c09a5a45db5ef37297712ba2417ae2c16eface76 9567ff80cc6310ce8b66b907e1ad1e5636419898; do
    git -C /opt/gnulib worktree add -f /opt/gl-${g:0:4} $g > /dev/null 2>&1
  done ;;
compiler)
  quiet cmake -S /opt/compiler -B /opt/cbuild -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Release
  quiet cmake --build /opt/cbuild -j$J --target newlangc
  cp /opt/cbuild/newlangc /opt/newlangc ;;
item)
  i=$2; read -r url fix file < <(python3 -c "import json;d=json.load(open('/bench/items.json'))['$i'];print(d['url'],d['fix'],d['file'])")
  d=/trees/$i/bug; mkdir -p /trees/$i; at "$url" $d "$fix"; cd $d
  git checkout -q "$fix^" -- "$file"   # 木は直した後の版で、対象のファイルだけ直す前
  S="-g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer"
  case $i in
  3 | 54 | 95) quiet meson setup _b -Dbuildtype=debugoptimized -Db_sanitize=address,undefined -Db_lundef=false -Ddoc=disabled -Dtests=enabled; quiet ninja -C _b ;;
  82) quiet meson setup _b -Dglib:tests=false -Dharfbuzz:tests=disabled -Db_sanitize=address,undefined -Db_lundef=false -Dintrospection=disabled -Dbuild-testsuite=true -Ddocumentation=false; quiet ninja -C _b tests/testmisc ;;
  4 | 5) quiet autoreconf -fi; quiet ./configure --enable-maintainer-mode --disable-debuginfod --disable-libdebuginfod --enable-sanitize-address --enable-sanitize-undefined CFLAGS="-g -O1 -Wno-error"; quiet make -j$J ;;
  26 | 43 | 94) export CFLAGS="$S"; quiet ./configure --disable-extensions; quiet make -j$J ;;
  61) quiet autoreconf -fi; CFLAGS="$S" quiet ./configure --disable-documentation --disable-openssl --disable-shared; quiet make -j$J ;;
  93) quiet autoreconf -fi; CFLAGS="$S" quiet ./configure --with-json --disable-man-doc; quiet make -j$J ;;
  7) NOCONFIGURE=1 quiet ./autogen.sh; quiet autoreconf -fi; CFLAGS="$S" quiet ./configure --disable-introspection --disable-gtk-doc; quiet make -j$J ;;
  2 | 15 | 30 | 58)
    g=$(git ls-files -s gnulib | cut -c8-11)
    quiet ./bootstrap --skip-po --no-git --force --gnulib-srcdir=/opt/gl-$g --copy
    CFLAGS="$S" quiet ./configure --disable-gcc-warnings --disable-nls --with-ssl=no; quiet make -j$J ;;
  esac ;;
esac
