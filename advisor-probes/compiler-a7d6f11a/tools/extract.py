import subprocess,hashlib,os
G=['git','-C','/home/user/NewLang_Evidence']
def out(*a): return subprocess.run(G+list(a),capture_output=True).stdout
os.makedirs('/tmp/w/in',exist_ok=True); seen={}; 
bs=[b for b in out('for-each-ref','--format=%(refname)','refs/remotes/origin/claude','refs/remotes/origin/archive').decode().split()]
for b in bs:
    n=0
    for l in out('ls-tree','-r','-z',b).decode().split('\0'):
        if not l: continue
        m,p=l.split('\t'); 
        if not p.endswith(('.nl','.pank')): continue
        h=m.split()[2]; n+=1
        if h not in seen: seen[h]=b.split('origin/')[1]+':'+p
    if n: print(b,n)
hs=list(seen); r=subprocess.run(G+['cat-file','--batch'],input='\n'.join(hs).encode()+b'\n',capture_output=True).stdout
i=0
for h in hs:
    j=r.index(b'\n',i); sz=int(r[i:j].split()[2]); d=r[j+1:j+1+sz]; i=j+2+sz
    open(f'/tmp/w/in/{h[:16]}.nl','wb').write(d)
open('/tmp/w/in.idx','w').writelines(f'{h[:16]}\t{seen[h]}\n' for h in hs); print(len(hs))
