# usage: build.sh TREE OUT [flags]
. /tmp/env.sh; T=$1 O=$2; shift 2; mkdir -p $O.d
F=$(cd $T; ls src/*.c | grep -v "llvm\|codegen")
[ -z "$F" ] && F=$(cd $T; ls src/*.c)
echo $F | tr ' ' '\n' | xargs -P4 -I{} sh -c 'gcc-14 -O1 -g -w -std=c17 -D_GNU_SOURCE '"$*"' -I'$T'/src -I'$T'/include -c '$T'/{} -o '$O'.d/$(basename {}).o'
gcc-14 $* $O.d/*.o -o $O 2>&1 | head -5
