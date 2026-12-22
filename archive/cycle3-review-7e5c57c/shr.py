import sys,re,subprocess,os
exec(open('vf.py').read().split("if __name__")[0])
def gen(seed):
    want='rare' if seed%4==3 else 'legal'
    for i in range(3000):
        z=prog(G(seed*10000+i),want)
        if z: return z[0]
def res(N,t,tag):
    p=f'/tmp/ev/v/_{tag}.nl'; open(p,'w').write(t); q=subprocess.run([N,'--check',p],capture_output=True,text=True)
    if q.returncode: return 'R '+re.findall(r'error\((\w+)\)(\[[^]]*\])',q.stderr+q.stdout)[0].__str__()
    q=subprocess.run([N,p],capture_output=True,text=True); return 'C17' if q.returncode else 'ok'
def shrink(t,keep):
    ch=True
    while ch:
        ch=False; L=t.split('\n')
        for i in range(len(L)):
            for w in(4,3,2,1):
                u='\n'.join(L[:i]+L[i+w:])
                if len(u)<len(t) and keep(u): t=u; ch=True; break
            if ch: break
        if not ch:
            for m in re.finditer(r"let r\d = f\([^;]*; assert\([^;]*; ",t):
                u=t.replace(m[0],'',1)
                if keep(u): t=u; ch=True; break
    return t
