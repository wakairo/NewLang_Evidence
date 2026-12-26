# full15.sh N : copy the working tree, build all, run the full CTest there
. /home/user/w/env.sh; N=$1; D=/home/user/w/t15_$N; mkdir -p $D/src; tar c --exclude=.deps --exclude=.git . | tar x -C $D/src; ln -s /home/user/NewLang_Compiler/.deps $D/src/.deps
cd $D/src; git init -q; echo .deps>.git/info/exclude; git add -A; git -c user.name=x -c user.email=x@x commit -qm x
cmake -G Ninja -S . -B $D/b -DCMAKE_BUILD_TYPE=Release >/dev/null; cmake --build $D/b 2>&1 | grep -v "^\[" | tail -20; cd $D/b; ctest -j4 --timeout 900 > ../ctest.log 2>&1; tail -3 ../ctest.log
