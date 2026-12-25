cd /tmp/mt; cp /tmp/r5/src/array4.c src/
#=g++-14 cmake -S /tmp/mt -B /tmp/bmt -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release >/dev/null
for k in $1; do cp /tmp/r5/src/{integer_guard,semantic_check,array4}.c src/; python3 - $k <<'P'
import sys
k=sys.argv[1]
R={'call-unknown':('semantic_check.c','            if (span_type(c, function->parameters[i]))\n                nl_formal_span(c, &weakened);','            if (span_type(c, function->parameters[i]) &&\n                !unknown_span(&body, first_place, &weakened, call_span))\n                goto failure;'),
'option-unknown':('semantic_check.c','    if (given) {\n        span = c->values[given - 1];','    if (given && check->depth > 100000) {\n        span = c->values[given - 1];'),
'start-zero':('integer_guard.c','        span->span_start += (size_t)first.constant;\n        span->span_length -= (size_t)first.constant;','        span->span_length -= (size_t)first.constant;')}
f,a,b=R[k]; p='src/'+f; s=open(p).read(); assert s.count(a)==1,(k,s.count(a)); open(p,'w').write(s.replace(a,b))
P
cmake --build /tmp/bmt --target newlangc 2>&1 | grep -E "error"; cp /tmp/bmt/newlangc /tmp/mut-$k; done; ls /tmp/mut-*
