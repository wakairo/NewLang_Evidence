import subprocess,hashlib,os
R='/home/user/NewLang_Evidence'
g=lambda *a:subprocess.run(['git','-C',R,*a],capture_output=True).stdout
seen={}
refs=g('for-each-ref','--format=%(refname)','refs/remotes/origin').decode().split()
for r in refs:
    if 'project-thread' not in r and 'archive/cycle' not in r: continue
    for l in g('ls-tree','-r',r).decode(errors='replace').splitlines():
        m,p=l.split('\t',1)
        if p.endswith('.nl') and ('advisor-probes' in p or 'archive/cycle' in r): seen.setdefault(m.split()[2],r.split('/')[-1]+':'+p)
print(len(seen))
os.makedirs('/tmp/in',exist_ok=True)
sh=list(seen); out=subprocess.run(['git','-C',R,'cat-file','--batch'],input='\n'.join(sh).encode()+b'\n',capture_output=True).stdout
i=0;ix=open('/tmp/in.idx','w')
for s in sh:
    j=out.index(b'\n',i); n=int(out[i:j].split()[2]); open(f'/tmp/in/{s}.nl','wb').write(out[j+1:j+1+n]); i=j+2+n; ix.write(f'{s}\t{seen[s]}\n')
