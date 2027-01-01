#!/bin/bash
# at.sh SHA : 組み立てて、例の終了コードを1行で出す
S=$1; export PATH=/tmp/w/ccbin:$PATH; K=/tmp/b/bin/$S
if [ ! -x $K ]; then D=/tmp/b/t$S; git -C /home/user/NewLang_Compiler worktree add -q --detach $D $S 2>/dev/null
 cmake -S $D -B $D/bb -G Ninja -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS=-Wno-error >$D.log 2>&1 && ninja -j2 -C $D/bb newlangc >>$D.log 2>&1; cp $D/bb/newlangc $K 2>/dev/null
 git -C /home/user/NewLang_Compiler worktree remove --force $D; fi
[ -x $K ] || { echo "$S 組めない $(grep -m1 -i error /tmp/b/t$S.log | cut -c1-150)"; exit; }
o="$S $(git -C /home/user/NewLang_Compiler log -1 --format=%cs $S)"; for p in num bool order len ctl; do timeout 60 $K --check /tmp/b/p/$p.nl >/tmp/b/o$S 2>&1; c=$?; o="$o $p=$c$(grep -o '\[[A-Z0-9-]*\]' /tmp/b/o$S | head -1)"; done; echo "$o"
