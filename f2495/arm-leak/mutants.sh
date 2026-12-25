rm -rf /tmp/mt; cp -r /tmp/r4 /tmp/mt; rm -f /tmp/mt/.git; cd /tmp/mt
CC=gcc-14 CXX=g++-14 cmake -S /tmp/mt -B /tmp/bmt -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release >/dev/null
m(){ cp /tmp/r4/src/integer_guard.c src/; python3 - "$1" <<'P'
import sys
k=sys.argv[1]; p='src/integer_guard.c'; s=open(p).read()
R={'definition':('if (!n || !linear_evaluated(l, index))','if (!n)'),
'carried':(' ||\n        !linear_evaluated(l, index))\n        return facts;',')\n        return facts;'),
'comparison-only':('if (!n || !linear_evaluated(l, index))','if (!n || ((n->kind == NL_CHECKED_IF || n->kind == NL_CHECKED_MATCH) && !linear_evaluated(l, index)))'),
'any-arm':('!choice || choice->normal_arms != 1 || !root ||\n                root->terminates','!choice || !root'),
'loop-body':('} else if (f->scalar_loop_owner) {\n            return false;','} else if (f->scalar_loop_owner) {\n            f = f->scalar_loop_owner;')}
a,b=R[k]; assert s.count(a)==1,k; open(p,'w').write(s.replace(a,b))
P
cmake --build /tmp/bmt --target newlangc 2>&1 | grep -E " error |warning"; cp /tmp/bmt/newlangc /tmp/mut-$1; }
for k in definition carried comparison-only any-arm loop-body; do m $k; done; ls /tmp/mut-*
