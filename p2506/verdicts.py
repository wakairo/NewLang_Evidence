import runpy,sys,subprocess,re
M=runpy.run_path('/home/user/NewLang_Compiler/tests/p2506/loops.py')
c=sys.argv[1]
def go(n,t,code):
    open('/tmp/lt.nl','w').write(t); r=subprocess.run([c,'/tmp/lt.nl'],capture_output=True,text=True)
    m=re.search(r'\[(.*?)\]',r.stderr); g=m[1] if m else 'ok'
    if g!=code: print(n,'want',code,'got',g,r.stderr[:200])
A=M["alone"]
for n,(b,v,w) in M['LOOPS'].items():
    go(n,M['program'](b,v),'ok')
    for k,(o,x,code) in w.items(): go(n+"-"+k,A(M["program"](M["changed"](b,o,x),v)),code)
for n,b in M['CIRCULAR'].items(): go(n,A(M["program"](b,lambda *a:0)),M['ELEMENT'])
for n,(b,c2) in M["BEYOND"].items(): go(n,A(M["program"](b,lambda *a:0)),c2)
