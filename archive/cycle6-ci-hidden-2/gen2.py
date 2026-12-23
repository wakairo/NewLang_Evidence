"""Round 2: random faults in src/, chosen WITHOUT looking at any test or .nl result. gen2.py CHECKOUT OUT SEED COUNT"""
import sys,re,random,subprocess,json,concurrent.futures as cf
from pathlib import Path
sys.argv[1:]; C,O,seed,count=Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); R=random.Random(seed)
O.mkdir(); subprocess.run(f'git -C {C} archive HEAD | tar x -C {O}',shell=True,check=True)
src=O/'src'; E0=Path('/tmp/evw/archive/cycle6-ci-hidden-1')
s=(E0/'sel.py').read_text(); ns={'re':re}; exec(s[s.index('def conv('):s.index('def loc(')],ns); conv=ns['conv']
m=(E0/'mut.py').read_text(); ops=eval(re.search(r'^ops=(.*)$',m,re.M)[1]); pat=re.search(r"re\.search\(r'(.*?)',l\)\]",m)[1]
used={(r['file'],r['old']) for r in map(json.loads,open(E0/'mutants.jsonl'))}
sites=[(p,i) for p in sorted(src.iterdir()) for i,l in enumerate(p.read_text().split('\n')) if p.suffix in('.c','.h') and not l.lstrip().startswith(('//','*','/*','#')) and re.search(pat,l)]
R.shuffle(sites); print('sites',len(sites))
H='extern char *getenv(const char *);\nextern int atoi(const char *);\n'
H=f'#ifndef CHF\n#define CHF\n{H}'+'static inline int chf(int n) { static int s = -2; if (s == -2) { const char *v = getenv("CHF"); s = v ? atoi(v) : -1; } return s == n; }\n#endif\n'
inc={}
for p in src.iterdir():
    if p.suffix in('.c','.h'): inc[p.name]=set(re.findall(r'#include "([\w./]+)"',p.read_text()))
def users(h):
    out,todo={h},[h]
    while todo:
        x=todo.pop()
        for f,i in inc.items():
            if x in {Path(q).name for q in i} and f not in out: out.add(f); todo.append(f)
    return sorted(f for f in out if f.endswith('.c'))[:3]
def ok(p,text):
    t=O/'src'/p.name; keep=t.read_text(); t.write_text(H+text)
    try: return all(subprocess.run(['gcc-14','-std=c17','-fsyntax-only','-Wall','-Wextra','-Wpedantic','-Werror','-I',O/'include','-I',src,src/f],capture_output=True).returncode==0 for f in ([p.name] if p.suffix=='.c' else users(p.name)))
    finally: t.write_text(keep)
pick=[]; taken={}
for p,j in sites:
    if len(pick)==count: break
    L=p.read_text().split('\n')
    if (p.name,L[j]) in used: continue
    c=[(a,z) for a,z in ops if re.search(a,L[j])]
    if not c: continue
    a,z=R.choice(c); r={'file':p.name,'line':j+1,'old':L[j],'new':re.sub(a,z,L[j],count=1)}
    k=conv(r,len(pick)+1,L,j)
    if not k or any(not(k[1]<x or k[0]>y) for x,y in taken.get(p,[])): continue
    M=L[:k[0]]+k[2].split('\n')+L[k[1]+1:]
    if p.suffix=='.h' and not users(p.name): continue
    if not ok(p,'\n'.join(M)): continue
    r['id']=len(pick)+1; pick.append((r,p,k)); taken.setdefault(p,[]).append(k[:2])
for p in taken:
    L=p.read_text().split('\n')
    for r,q,k in sorted((x for x in pick if x[1]==p),key=lambda x:-x[2][0]): L[k[0]:k[1]+1]=k[2].split('\n')
    p.write_text(H+'\n'.join(L))
json.dump([r for r,*_ in pick],open(str(O)+'.json','w'),indent=1,ensure_ascii=False)
for r,*_ in pick: print(r['id'],r['file'],r['line'],r['new'].strip()[:80])
