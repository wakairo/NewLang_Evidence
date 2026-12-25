import runpy,sys,subprocess,re,os
T=f'/tmp/lt{os.getpid()}.nl'
M=runpy.run_path('/home/user/NewLang_Compiler/tests/p2506/loops.py')
for n,t,code in (c for g in M['cases']() for q in g for c in q):
    open(T,'w').write(t); r=subprocess.run([sys.argv[1],T],capture_output=True,text=True)
    m=re.search(r'\[(.*?)\]',r.stderr); g=m[1] if m else None
    if g!=code: print(n,'want',code,'got',g,r.stderr[:90])
os.remove(T)
