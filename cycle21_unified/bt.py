import sys,os,subprocess,collections,concurrent.futures as cf,hashlib
b=sys.argv[1]; files=[l.strip() for l in open(sys.argv[2])]; out=sys.argv[3]
os.makedirs(out,exist_ok=True)
def one(f):
    lib=b'export(c)' in open(f,'rb').read()
    r=[]
    st=''
    k=hashlib.md5(f.encode()).hexdigest()[:12]
    for old in (0,1):
        env=dict(os.environ,NL_STAT='1')
        B=sys.argv[4] if old else b
        L=f"{out}/{k}.{'o' if old else 't'}"
        try: p=subprocess.run([B,'--emit-c-library',L,f] if lib else [B,f],capture_output=True,env=env,timeout=100)
        except subprocess.TimeoutExpired: r.append(('T',b'')); continue
        c=p.stdout
        if lib: 
            try: c=open(L+'.c','rb').read()
            except OSError: c=b''
        elif p.returncode==0: open(L+'.c','wb').write(c)
        e=p.stderr.decode(errors='replace').splitlines()
        if not old: st=[l for l in e if l.startswith(('TOLD','LOST'))]
        d='\n'.join(l for l in e if not l.startswith(('TOLD','LOST')))
        r.append((p.returncode,d))
    return f,k,r,st
cnt=collections.Counter()
with cf.ThreadPoolExecutor(2) as ex, open(out+'/res','w') as res:
    for f,k,r,st in ex.map(one,files):
        t=[l for l in st if l.startswith('TOLD')]
        w=' '.join(t[-1].split()[1:3]).split(' told')[0] if t else 'none'
        if t and 'opened 0' not in t[-1]: w+='+opened'
        same = 'same' if r[0]==r[1] else ('RC' if r[0][0]!=r[1][0] else 'DIAG')
        cnt[(w,same,r[1][0])]+=1
        res.write(f"{same}\t{w}\t{r[0][0]}\t{r[1][0]}\t{k}\t{f}\t{' ; '.join(st)}\n")
for k,v in cnt.most_common(): print(v,k)
