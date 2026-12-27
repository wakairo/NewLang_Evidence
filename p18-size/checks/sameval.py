import sys,re,subprocess,shutil,tempfile
from pathlib import Path
s=open('/tmp/p18/fin/tests/p2567/values.py').read().replace('sys.exit(main())',''); sys.argv=['v','x']; __file__='/tmp/p18/fin/tests/p2567/values.py'; exec(s)
from concurrent.futures import ThreadPoolExecutor
def go(f):
    src=open(f).read(); out=[]
    with tempfile.TemporaryDirectory() as d:
        for i,x in enumerate(('/tmp/p18/nl_5c','/tmp/p18/fb/newlangc')):
            c=subprocess.run([x,f],capture_output=True,text=True).stdout
            t=c; how='prints'
            try: t=with_prints(c,src)
            except Exception as e: how='plain '+repr(e)[:60]
            p=Path(d)/f'{i}.c'; p.write_text(t)
            r=subprocess.run(['gcc','-std=c17','-O1','-fsanitize=address,undefined',str(p),'-o',str(p)+'x'],capture_output=True,text=True)
            if r.returncode: out.append(('cc',r.stderr[:200])); continue
            r=subprocess.run([str(p)+'x'],capture_output=True,text=True); out.append((r.returncode,r.stdout,r.stderr[:200],how))
    return f[13:],out
with ThreadPoolExecutor(3) as p: R=list(p.map(go,open('/tmp/p18/cdiff.txt').read().split()))
def key(o): # main's values by name
    L=o[1].splitlines() if len(o)>2 else o
    return o[0],[l for l in L]
print(len(R),'same',sum(key(o[0])==key(o[1]) and o[0][0]==0 for _,o in R),'with prints',sum(o[0][-1]==o[1][-1]=='prints' for _,o in R))
for n,o in R:
    if key(o[0])!=key(o[1]) or o[0][-1]!='prints' or o[1][-1]!='prints': print(n,[ (x[0],x[-1],len(x[1])) for x in o])
print('---')
def parts(o):
    L=o[1].splitlines(); return [l for l in L if l.startswith('call')],[l for l in L if l.startswith('if')],{l.split()[1]:l.split()[2] for l in L if l.startswith('let')}
for n,(a,b) in R:
    if key(a)!=key(b):
        A,B=parts(a),parts(b); print(n[-60:],'calls',A[0]==B[0],'ifs',A[1]==B[1],'lets common equal',all(B[2].get(k)==v for k,v in A[2].items()), '' if A[0]==B[0] else (A[0][:4],B[0][:4]))
