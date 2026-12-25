rm -rf /tmp/mt; cp -r /tmp/r5 /tmp/mt; rm -f /tmp/mt/.git; cd /tmp/mt
CC=gcc-14 CXX=g++-14 cmake -S /tmp/mt -B /tmp/bmt -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release >/dev/null
for k in $1; do cp /tmp/r5/src/{integer_guard,semantic_check,array4}.c src/; python3 - $k <<'P'
import sys
k=sys.argv[1]
R={'separate':('semantic_check.c','if (c->places[i].type == array && c->places[i].independent_root)','if (0)'),
'option-unknown':('semantic_check.c','    if (given) {\n        span = c->values[given - 1];','    if (given && check->definition) {\n        span = c->values[given - 1];'),
'exact-index':('semantic_check.c','            index = (NLIntegerRange){0, array.element_count - 1};\n        const size_t alt','            index = index.lower == index.upper && index.lower < 2 ? index : (NLIntegerRange){0, 0};\n        const size_t alt'),
'one-length':('integer_guard.c','                            .value = original,\n                            .maximum','                            .value = 1,\n                            .maximum'),
'empty-first':('array4.c','        span->span_length = c->types[array - 1].view.element_count;','        span->span_length = 1;'),
'first-only':('integer_guard.c','        *range = (NLIntegerRange){0, span.span_length - 1};\n    return true;\n}\n\nbool nl_integer_span_element_range','        *range = (NLIntegerRange){0, 0};\n    return true;\n}\n\nbool nl_integer_span_element_range')}
f,a,b=R[k]; p='src/'+f; s=open(p).read(); assert s.count(a)==1,(k,s.count(a)); open(p,'w').write(s.replace(a,b))
P
cmake --build /tmp/bmt --target newlangc 2>&1 | grep -E "error"; cp /tmp/bmt/newlangc /tmp/mut-$k; done; ls /tmp/mut-*
