# build.sh SHA 名前：候補を /tmp/c/名前-{b,u,n,a,always,never,l60000,l15000} に組む（元の木は /tmp/c/名前）
set -e; S=$1; N=$2; C=/tmp/c; mkdir -p $C; [ -d $C/$N ] || git -C /home/user/NewLang_Compiler worktree add -q --detach $C/$N $S; git -C $C/$N checkout -q $S
g(){ local t=$1 s=$2; shift 2; cmake -S $s -B $C/$N-$t -G Ninja -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF "$@" >/dev/null && ninja -j2 -C $C/$N-$t newlangc | tail -1; }
R=-DCMAKE_BUILD_TYPE=Release; D=-DCMAKE_BUILD_TYPE=RelWithDebInfo
for L in 60000 15000; do rm -rf $C/$N-s$L; mkdir $C/$N-s$L; git -C $C/$N archive HEAD | tar x -C $C/$N-s$L; sed -i "s/ORDINARY_FUNCTION = 4000000/ORDINARY_FUNCTION = $L/" $C/$N-s$L/src/semantic_check.c; grep -q "FUNCTION = $L" $C/$N-s$L/src/semantic_check.c; done
g b $C/$N $R & g l60000 $C/$N-s60000 $R & wait; g l15000 $C/$N-s15000 $R & [ -n "$3" ] && wait && exit
g n $C/$N $R -DNEWLANG_REUSE_ANSWERS=OFF & wait; g u $C/$N $D -DNEWLANG_SANITIZER=undefined & g a $C/$N $D -DNEWLANG_SANITIZER=address & wait
g always $C/$N $R -DNEWLANG_SUMMARY_RETURN=always & g never $C/$N $R -DNEWLANG_SUMMARY_RETURN=never & wait
