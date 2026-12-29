#!/bin/bash
# Track F の道具が待っている置き場所を作る。NewLang_Evidence の branch claude/project-thread-rtu8lt の中で動かす。
#   bash handover/f/setup.sh NewLang_Compilerのclone [SHA]
# /tmp/pool と /tmp/trk（公開の集合 20,389本）、/tmp/w/{ccbin,tmix,goal}、/tmp/c/<SHAの頭8字>-{b,e,v}/newlangc ができる。
set -eu
here=$(cd "$(dirname "$0")" && pwd); src=$1; sha=$(git -C "$src" rev-parse "${2:-fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79}"); n=${sha:0:8}
mkdir -p /tmp/w/ccbin /tmp/w/tmix /tmp/w/dbgd /tmp/c
tar -C /tmp -xJf "$here/public-corpus.tar.xz"
cp -r "$here/helpers/." /tmp/w/
for x in gcc cc; do ln -sfn "$(command -v gcc-14)" /tmp/w/ccbin/$x; done
git -C "$here" fetch -q origin track-t-memo
for f in mix.py pank.py; do git -C "$here" show FETCH_HEAD:archive/cycle19-scale/$f > /tmp/w/tmix/$f; done
[ -d /tmp/c/$n ] || git -C "$src" worktree add -q --detach /tmp/c/$n "$sha"
for v in b:needed e:always v:never; do
  cmake -S /tmp/c/$n -B /tmp/c/$n-${v%%:*} -G Ninja -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DNEWLANG_SUMMARY_ENTRIES=${v##*:} > /dev/null
  ninja -C /tmp/c/$n-${v%%:*} newlangc | tail -1
done
echo "できた: /tmp/c/$n-{b,e,v}/newlangc"
