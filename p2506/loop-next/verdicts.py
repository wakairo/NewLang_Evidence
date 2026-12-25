import runpy,sys,subprocess,re
M=runpy.run_path('/home/user/w/ln/tests/p2506/loops.py')
for n,t,code in (c for g in M['cases']() for q in g for c in q):
    open('/tmp/lt.nl','w').write(t); r=subprocess.run([sys.argv[1],'/tmp/lt.nl'],capture_output=True,text=True)
    m=re.search(r'\[(.*?)\]',r.stderr); g=m[1] if m else None
    if g!=code: print(n,'want',code,'got',g,r.stderr[:90])
