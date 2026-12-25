# PR 2511 の e77ffc07 の守りを弱めた版を作る（field、keeps。len は最初の版で作った: 長さを、値の一覧で最初に見つかった長さにする）。pathは作業環境のもの。
import subprocess
A=('src/semantic_check.c',"        result.length_value = c->values[root.current_value - 1].length_value;\n    if (!full)","""        for (size_t q = 0; q < c->value_count; ++q)
            if (c->values[q].length_value) {
                result.length_value = c->values[q].length_value;
                break;
            }
    if (!full)""")
B=('src/integer_guard.c',"                part = n->field.old_value;","""                for (size_t q = 0; q <= i && !part; ++q)
                    if (f->nodes[q].kind == NL_CHECKED_FIELD_READ &&
                        f->nodes[q].field.child == n->field.child)
                        part = f->nodes[q].field.old_value;
            }""")
a0="                     n->value_use == NL_VALUE_COPIED)\n                part = n->field.old_value;"
B=('src/integer_guard.c',a0,"                     n->value_use == NL_VALUE_COPIED) {\n"+B[2])
K=('src/semantic_check.c',"    for (size_t depth = 0; depth < NL_SEMANTIC_MAX_DEPTH; ++depth) {\n        const NLSemanticValueView *const v = &edge->values[id - 1];\n        if (v->owner_place)\n            return v->owner_place <= places","    if (id)\n        return true;\n    for (size_t depth = 0; depth < NL_SEMANTIC_MAX_DEPTH; ++depth) {\n        const NLSemanticValueView *const v = &edge->values[id - 1];\n        if (v->owner_place)\n            return v->owner_place <= places")
for n,(f,a,b) in dict(field=B,keeps=K).items():
    d='/tmp/mu_'+n; subprocess.run(f'rm -rf {d}; mkdir -p {d}/s; git -C /tmp/r1 archive HEAD | tar x -C {d}/s',shell=True,check=True)
    s=open(f'{d}/s/{f}').read(); assert s.count(a)==1,n; open(f'{d}/s/{f}','w').write(s.replace(a,b))
    r=subprocess.run(f'CC=gcc-14 CXX=g++-14 cmake -S {d}/s -B {d}/b -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release && cmake --build {d}/b --target newlangc',shell=True,capture_output=True,text=True); print(n,r.returncode,r.stdout[-300:] if r.returncode else '')
