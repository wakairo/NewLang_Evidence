export PATH=/home/user/w/bin:$PATH
W=/home/user/w
bld(){ [ -d $W/${1:-b1} ] || cmake -G Ninja -S /home/user/NewLang_Compiler -B $W/${1:-b1} -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=${2:-Release} -DCMAKE_C_COMPILER=gcc-14 >/dev/null; ninja -C $W/${1:-b1} newlangc 2>&1 | grep -E "error|warning|FAILED" -A6 | head -40; }
probe(){ (cd $W/probes; ls $2 | xargs -P4 -n1 bash run.sh $W/${1}/newlangc | sort); }
