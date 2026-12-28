import subprocess,re
def rc(b,t): return subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True).returncode
good=lambda t: rc('nb/newlangc',t)==0 and rc('c0/newlangc',t)==0 and rc('in-n/b/newlangc',t)==3
L=open('lost60.nl').read().strip().split('\n'); assert good('\n'.join(L)+'\n')
ch=True
while ch:
    ch=False
    for i in range(len(L)-1,-1,-1):
        T=L[:i]+L[i+1:]
        if T and good('\n'.join(T)+'\n'): L=T; ch=True; continue
        parts=re.split(r'(?= let v\d+ = )',L[i])
        for k in range(len(parts)-1,0,-1):
            p=parts[k]; m=re.match(r"( let v\d+ = .*?;)( (?!let).*)?$",p) if k==len(parts)-1 else None
            q=parts[:k]+([m.group(2) or ''] if m else [])+parts[k+1:]
            T=L[:i]+[''.join(q)]+L[i+1:]
            if good('\n'.join(T)+'\n'): L=T; parts=q; ch=True
print('\n'.join(L)); open('lost-small.nl','w').write('\n'.join(L)+'\n')
