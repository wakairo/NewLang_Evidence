"""Move the body of every accepted main into a function that main calls. usage: wrapmain.py TREE BIN..."""
import subprocess,sys,re,collections,os,concurrent.futures as cf
T,B=sys.argv[1],sys.argv[2:]
fs=[f for f in subprocess.run(['git','-C',T,'ls-files','*.nl'],capture_output=True,text=True).stdout.split()]
def go(a):
    i,f=a
    try:s=open(f'{T}/{f}').read()
    except Exception:return None
    if len(re.findall(r'\bfn\s+main\s*\(\s*\)',s))!=1 or 'inner_entry' in s:return None
    r=[]
    p=f'/tmp/w/wm{i}.nl'
    for b in B:
        o=[]
        for t in (s,re.sub(r'\bfn(\s+)main(\s*\(\s*\))',r'fn\1inner_entry\2',s)+'\nfn main() -> unit { inner_entry(); unit }\n',re.sub(r'\bfn(\s+)main(\s*\(\s*\))',r'fn\1inner_entry\2',s)+'\nfn main() -> unit { inner_entry(); inner_entry(); unit }\n'):
            open(p,'w').write(t)
            try:q=subprocess.run([b,p],capture_output=True,text=True,timeout=30);o.append((q.returncode,(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',q.stderr) or ['-'])[0]))
            except subprocess.TimeoutExpired:o.append(('time',''))
        r.append(tuple(o))
    os.remove(p);return f,r
with cf.ThreadPoolExecutor(4) as ex:R=[x for x in ex.map(go,enumerate(fs)) if x]
print(len(R))
for k,b in enumerate(B):
    c=collections.Counter(r[k] for f,r in R if r[k][0][0] in (0,4)); print('==',b)
    for x,n in c.most_common(): 
        if x[1][0]!=x[0][0] or x[2][0]!=x[0][0]:print(n,x,[f for f,r in R if r[k]==x][:3])
