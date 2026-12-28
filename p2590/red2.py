import subprocess,sys,re,os,time
from concurrent.futures import ThreadPoolExecutor
src=open(sys.argv[1]).read(); OLD=sys.argv[2]; T=float(sys.argv[3]); out=sys.argv[4]; end=time.time()+float(sys.argv[5])
def rc(v,t,i,lim):
    p=f'/tmp/m/red/{os.getpid()}-{i}.nl'; open(p,'w').write(t)
    try: return subprocess.run(['/tmp/m/'+v,'--check',p],capture_output=True,timeout=lim).returncode
    except subprocess.TimeoutExpired: return -1
def ok(t,i=0):
    p=f'/tmp/m/red/{os.getpid()}-{i}.nl'; open(p,'w').write(t)
    if subprocess.run(['/tmp/m/n41','--check',p],capture_output=True).returncode: return False
    q=subprocess.run(['/tmp/m/'+OLD,'--check',p],capture_output=True,text=True)
    return q.returncode==3 and 'PRECISION' in q.stderr
def cands(t):
    L=t.split('\n')
    # balanced line blocks
    for n in range(len(L),0,-1):
        for a in range(len(L)-n+1):
            b='\n'.join(L[a:a+n])
            if b.count('{')==b.count('}') : yield '\n'.join(L[:a]+L[a+n:])
    # simplify if-expr, returns, args
    for m in re.finditer(r'if \([^()]*\) \{ (\w+) \} else \{ (\w+) \}',t):
        for g in(1,2): yield t[:m.start()]+m.group(g)+t[m.end():]
    for m in re.finditer(r'(return|break) (\w+)(\([^()]*\))?;',t):
        if m.group(0)[len(m.group(1))+1:-1]!='usize(0)': yield t[:m.start()]+m.group(1)+' usize(0);'+t[m.end():]
    names=[]
    for m in re.finditer(r'\b[a-z]+_\d+\b|\b[nm]\b',t):
        for x in names+['usize(0)']:
            if x!=m.group(0) and x<m.group(0): yield t[:m.start()]+x+t[m.end():]
    for m in re.finditer(r'[!\w]+(\([^()]*\))? (\|\||&&) ',t): yield t[:m.start()]+t[m.end():]
    for m in re.finditer(r' (\|\||&&) [!\w]+(\([^()]*\))?',t): yield t[:m.start()]+t[m.end():]
    # drop a loop variable
    for m in re.finditer(r'loop \(([^=]+) = ([^,]+), ([^=]+) = ([^)]+)\) \{',t):
        pass
start=True
if not start: sys.exit(1)
cur=src; ex=ThreadPoolExecutor(3)
go=True
while go and time.time()<end:
    go=False; c=[x for x in dict.fromkeys(cands(cur)) if x!=cur]
    for k in range(0,len(c),3):
        if time.time()>end: break
        r=list(ex.map(ok,c[k:k+3],range(3)))
        if any(r): cur=c[k+r.index(True)]; open(out,'w').write(cur); go=True; break
print(cur)
