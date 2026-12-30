import subprocess,hashlib,os,re
os.makedirs('/tmp/w/in',exist_ok=True)
G='/home/user/NewLang_Evidence'
br=[b.strip() for b in subprocess.run(['git','-C',G,'branch','-r','--format=%(refname:short)'],capture_output=True,text=True).stdout.split('\n') if re.match(r'origin/(claude|archive)/',b.strip())]
blobs={}
for b in br:
    for l in subprocess.run(['git','-C',G,'ls-tree','-r','-z',b],capture_output=True,text=True).stdout.split('\0'):
        if l.endswith(('.nl','.pank')):
            m,p=l.split('\t',1); blobs.setdefault(m.split()[2],b.replace('origin/','')+':'+p)
pr=subprocess.Popen(['git','-C',G,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
seen={}
for h,n in blobs.items():
    pr.stdin.write((h+'\n').encode());pr.stdin.flush()
    sz=int(pr.stdout.readline().split()[2]);d=pr.stdout.read(sz);pr.stdout.read(1)
    open(f'/tmp/w/in/{h}.nl','wb').write(d); seen[h]=n
open('/tmp/w/in.idx','w').write(''.join(f'{h}\t{n}\n' for h,n in seen.items()))
print(len(br),len(seen))
