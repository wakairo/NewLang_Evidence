import subprocess,sys,os,shutil
I='src/integer_guard.c';S='src/semantic_check.c'
M={
'trace':[(I,"            refused->kept[refused->count++] = loop->kept[i];","            {fprintf(stderr,\"REFUSED\\n\");refused->kept[refused->count++] = loop->kept[i];}")],
'entry-own':[(I,"    body->loop_relations->count = 0;\n","    (void)0;\n")],
'late-guard':[(I,"    if (l->before && !guard_precedes(l, g))","    if (false && l->before && !guard_precedes(l, g))")],
'no-continue':[(I,"            (kept &&\n             !exits_keep(body, relation, NL_EXIT_CONTINUE, path, &kept)))","            false)"),(I,"    const bool success =\n        exits_keep(body, relation, NL_EXIT_CONTINUE, path, kept);","    const bool success = true;")],
'own-prefix':[(S,"               returned.value && returned.value <= prefix &&\n               returned.value <= check->function_value_prefix &&","               returned.value &&")],
'own-noresult':[(S,"    if (check->terminated && !check->returned.type) {\n        if_precision(check, syntax->span);\n        return false;\n    }\n","")],
'own-pick':[(S,"        if (!(owner && picked) &&","        if (!owner &&")],
}
for n in sys.argv[1:]:
    d=f'/tmp/m/{n}'
    shutil.rmtree(d,ignore_errors=True); os.makedirs(d); subprocess.run(['git','-C','/tmp/r2','archive','--format=tar','-o',d+'.tar','HEAD'],check=True); os.makedirs(d+'/s'); subprocess.run(['tar','xf',d+'.tar','-C',d+'/s'],check=True); os.remove(d+'.tar')
    for f,a,b in M[n]:
        p=f'{d}/s/{f}';t=open(p).read(); assert t.count(a)==1,(n,a,t.count(a)); t=t.replace(a,b)
        if n=='trace': t='#include <stdio.h>\n'+t
        open(p,'w').write(t)
    r=subprocess.run(f'CC=gcc-14 CXX=g++-14 cmake -S {d}/s -B {d}/b -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release && cmake --build {d}/b --target newlangc',shell=True,capture_output=True,text=True)
    print(n,r.returncode,'' if r.returncode==0 else (r.stdout+r.stderr)[-800:],flush=True)
