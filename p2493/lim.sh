# name sed... : build a variant of the current source with edits
W=/home/user/w; n=$1; shift
rm -rf $W/v-$n; cp -r /home/user/NewLang_Compiler $W/v-$n; rm -rf $W/v-$n/.git
for e in "$@"; do a=$(md5sum $W/v-$n/src/semantic_check.c); sed -i "$e" $W/v-$n/src/semantic_check.c; [ "$a" = "$(md5sum $W/v-$n/src/semantic_check.c)" ] && echo "NO EDIT $e"; done
mkdir -p $W/l; [ -d $W/l/$n ] || cmake -G Ninja -S $W/v-$n -B $W/l/$n -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 >/dev/null
ninja -C $W/l/$n newlangc 2>&1 | grep -E "error|FAILED" -A5
