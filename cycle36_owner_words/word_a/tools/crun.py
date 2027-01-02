import sys,subprocess,re,os,tempfile
from concurrent.futures import ThreadPoolExecutor
A,B,L=sys.argv[1:4]; d=tempfile.mkdtemp()
def one(t):
    i,f=t; s=[subprocess.run([x,f],capture_output=True,text=True,errors='replace').stdout for x in(A,B)]
    if s[0]==s[1]: return None
    r=[]
    for j,c in enumerate(s):
        p=f'{d}/{i}_{j}'; open(p+'.c','w').write(c)
        g=subprocess.run(['gcc','-std=c17','-O1','-fsanitize=address,undefined','-w',p+'.c','-o',p],capture_output=True,text=True)
        if g.returncode: r.append(('cc',g.stderr[:200])); continue
        q=subprocess.run([p],capture_output=True,text=True,timeout=60); r.append((q.returncode,q.stdout,q.stderr[:200]))
    n=[len(set(re.findall(r'^static .*?(nl_fn_\d+)\(',c,re.M))) for c in s]
    sz=[len(c) for c in s]
    return f,r[0]==r[1],r[0],r[1],n,sz
with ThreadPoolExecutor(8) as e:
    for x in e.map(one,enumerate(open(L).read().split())):
        if x: print(os.path.basename(x[0]),x[1],x[2] if not x[1] else x[2][0],x[3] if not x[1] else '',x[4],x[5])
