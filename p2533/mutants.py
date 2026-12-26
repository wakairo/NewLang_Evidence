import subprocess,sys
R='/tmp/mt/'; 
M={

"packages":("src/semantic.c","if (heap && !packages)","if (heap && !packages && !count)"),
"loan":("src/semantic_check.c","(kind != NL_TYPE_REF || holder.kind == NL_TYPE_SUM)","kind != NL_TYPE_REF"),
"option-only":("src/semantic.c","                (view.kind == NL_TYPE_SUM","                (payload != entry->option_target || view.kind == NL_TYPE_SUM"),
"after-return":("src/semantic_check.c","    /* Each Return has settled every local of its own world, and some of them","    if (c->binding_count > check->function_binding_floor + 2) goto precision;\n    /* Each Return has settled every local of its own world, and some of them")}
subprocess.run("cmake -G Ninja -S /tmp/mt -B /tmp/mt/b -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 >/dev/null",shell=True)
for n,(f,a,b) in M.items():
    s=open(R+f).read(); assert s.count(a)==1,n; open(R+f,'w').write(s.replace(a,b))
    r=subprocess.run("ninja -C /tmp/mt/b newlangc",shell=True,capture_output=True,text=True); assert r.returncode==0,r.stdout[-500:]
    out=[]
    for t in (["p2533/run.py","places"],["p2533/run.py","0"],["p2507/forms.py"]):
        q=subprocess.run(["python3","-B","tests/"+t[0],"/tmp/mt/b/newlangc","gcc-14","none",*t[1:]],capture_output=True,text=True,cwd=R); out.append("pass" if not q.returncode else "FAIL "+q.stderr.strip().split("\n")[-1][:90])
    print(n,out,flush=True); open(R+f,'w').write(s)
