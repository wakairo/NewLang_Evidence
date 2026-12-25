[ -d /tmp/mt ] || { cp -r /tmp/r3 /tmp/mt; rm -f /tmp/mt/.git; }; cd /tmp/mt
[ -f /tmp/bmt/build.ninja ] || CC=gcc-14 CXX=g++-14 cmake -S /tmp/mt -B /tmp/bmt -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release >/dev/null
for k in $1; do cp /tmp/r3/src/{integer_guard,semantic}.c src/; python3 - $k <<'P'
import sys
k=sys.argv[1]; g='integer_guard.c'
R={
'carried':(g,' ||\n        !linear_evaluated(l, index, l->site))',')'),
'loop-body':(g,'} else if (f->scalar_loop_owner) {\n            return false;','} else if (f->scalar_loop_owner) {\n            f = f->scalar_loop_owner;'),
'any-arm':(g,'!choice || choice->normal_arms != 1 || !root ||\n                root->terminates','!choice || !root'),
'edge-all':(g,'        if (outer || !linear_evaluated(l, i, edge))\n            continue;','        if (outer || (scope.depth && !linear_evaluated(l, i, edge)))\n            continue;'),
'part-off':('semantic.c','    return copied_part(c, package, &offset);','    if (offset > 1)\n        --offset;\n    return copied_part(c, package, &offset);'),
'join-one':(g,'            if (linear_entails(l, other, f) ||','            if (i == 0 || linear_entails(l, other, f) ||'),
'break-first':(g,'joined = breaks++ ? join_facts(query, joined, answer) : answer;\n    }\n    return joined;\n}\n\n/* The value that an arm','joined = breaks++ ? joined : answer;\n    }\n    return joined;\n}\n\n/* The value that an arm'),
'variant-any':(g,'query->joined_site, arm->result_match_variant,','query->joined_site, 1,'),
'nested-sum':(g,'                inner.joined_site =\n                    sum_choice(&inner.fragment, arm->context, arm->root);','                (void)sum_choice;'),
}
f,a,b=R[k]; p='src/'+f; s=open(p).read(); assert s.count(a)==1,(k,s.count(a)); open(p,'w').write(s.replace(a,b))
P
cmake --build /tmp/bmt --target newlangc 2>&1 | grep -E "error"; cp /tmp/bmt/newlangc /tmp/mut-$k; done; ls /tmp/mut-*
