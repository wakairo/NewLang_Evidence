import json,subprocess,os,re,collections
W='/tmp/w/int/tests/'
n=json.load(open(W+'p2437/admitted.json')); o=json.load(open('/tmp/w/main/tests/p2437/admitted.json'))
N={f'{f}/{x}.nl' for f in n for x in n[f]}; O={f'{f}/{x}.nl' for f in o for x in o[f]}
print('admitted: main',len(O),'integrated',len(N),'gone',O-N,'new',len(N-O))
F=subprocess.run(['git','-C',W,'ls-files','*.nl'],capture_output=True,text=True).stdout.split()
def rc(c,p,*a): return subprocess.run([c,*a,W+p],capture_output=True)
T=collections.Counter(); ch=[]
for p in F:
    a,b=rc('./main',p).returncode,rc('./int',p).returncode
    if a!=b: ch.append((p,a,b)); T[a,b]+=1
print(len(F),T)
c={p for p,_,_ in ch}
print('changed but not in admitted:',sorted((p,a,b) for p,a,b in ch if p not in N))
print('new in admitted but not changed:',sorted((N-O)-c))
# run
bad=[]
r=collections.Counter()
for p,a,b in ch:
    if b: r['stop',b]+=1; continue
    q=rc('./int',p); open('/tmp/s15/chk/a.c','wb').write(q.stdout)
    k=subprocess.run(['/tmp/w/bin14/gcc-14' if os.path.exists('/tmp/w/bin14/gcc-14') else 'gcc-14','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','/tmp/s15/chk/a.c','-o','/tmp/s15/chk/a'],capture_output=True,text=True)
    if k.returncode: r['gcc']+=1; bad.append((p,k.stderr[:200])); continue
    try: x=subprocess.run(['/tmp/s15/chk/a'],capture_output=True,timeout=5)
    except subprocess.TimeoutExpired: r['endless']+=1; bad.append((p,'endless')); continue
    r['ran' if not x.returncode else 'fail']+=1
    if x.returncode: bad.append((p,x.stderr[:200]))
print(r,bad)
