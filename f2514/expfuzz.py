# python3 expfuzz.py newlangc 種 回数 FILE.nl… ：Cから呼べる形の関数を全部 export(c) にし、約束を守る乱数の引数で呼ぶ。
# 約束の内側で ASan/UBSan が鳴れば !!!。引数は、仕様（§31.1）の許す重なり（同じ要素型の範囲どうし、読むだけの組）も作る。
import re,sys,os,time,random,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
CT={**{f'{a}{b}':f'{"u" if a!="i" else ""}int{b}_t' for a in'ium' for b in(8,16,32,64)},'usize':'size_t','bool':'bool','byte':'uint8_t'}
V='(?:'+'|'.join(CT)+')'
P=[(rf'({V})','val',''),(rf'Option<({V})>','opt',''),(rf'Option<span<(read|write),\s*({V})>>','ospan',''),(rf'span<(read|write),\s*({V})>','span','nonnull '),
   (rf'ref<(read|write),\s*({V})>','ref','nonnull '),(rf'ref<(read|write),\s*Array<({V}),\s*([1-9]\d*)>>','arr','nonnull ')]
def split(s):
    o,d,c=[],0,''
    for x in s:
        d+=(x in'<(')-(x in'>)')
        if x==',' and not d: o.append(c); c=''
        else: c+=x
    return o+([c] if c.strip() else [])
def funcs(t):
    for m in re.finditer(r'\bfn\s+(\w+)\s*\(([^()]*)\)\s*->\s*([^{]*?)\s*\{',t):
        if m.group(1)=='main' or not re.fullmatch(V+'|unit',m.group(3)): continue
        ps=[]
        for p in split(m.group(2)):
            q=re.fullmatch(r'\s*(\w+)\s*:\s*(.*?)\s*',p,re.S); z=None
            for r,k,mark in P if q else ():
                a=re.fullmatch(r,q.group(2))
                if a: z=(k,a.groups(),mark,q.group(2)); break
            if not z: break
            ps.append(z)
        else: yield m.start(),m.end(),m.group(1),ps,m.group(3)
def export(t,fs):
    for s,e,n,ps,r in sorted(fs,reverse=True):
        names=[re.match(r'\s*(\w+)',p).group(1) for p in split(re.search(r'\(([^()]*)\)',t[s:e]).group(1))]
        t=t[:s]+f'export(c) fn x_{n}('+', '.join(f'{p[2]}{a}: {p[3]}' for a,p in zip(names,ps))+f') -> {r} {{'+t[e:]
        rest=len(f'export(c) fn x_{n}')
        t=t[:s+rest]+re.sub(rf'\b{n}\(',f'x_{n}(',t[s+rest:]); t=re.sub(rf'(?<!fn )\b{n}\(',f'x_{n}(',t[:s])+t[s:]
    return t
def vals(R,ty):
    if ty=='bool': return str(R.randrange(2))
    if ty[0]=='i': return R.choice(['0','1','2','3','-1','-2',f'INT{ty[1:]}_MIN',f'INT{ty[1:]}_MAX'])
    b='SIZE' if ty=='usize' else 'UINT8' if ty=='byte' else 'UINT'+ty[1:]
    return R.choice(['0','1','2','3','4','5','7','8','9','99',f'{b}_MAX',f'{b}_MAX-1'])
def call(R,n,ps):
    L=[]; A=[]; pool=collections.defaultdict(list); wr={(p[1][-1]) for p in ps if p[0] in('span','ospan') and p[1][0]=='write'}
    for i,(k,g,_,_) in enumerate(ps):
        if k=='val': A.append(f'({CT[g[0]]})({vals(R,g[0])})'); continue
        ty=g[0] if k=='opt' else g[1]; c=CT[ty]; sz=1 if k in('opt','ref') else int(g[2]) if k=='arr' else R.choice([0,0,1,1,2,3,4,8,9])
        if k in('opt','ospan') and R.random()<.3: A.append('NULL' if k=='opt' else f'NULL,{R.choice([0,1,9])}'); continue
        if k in('span','ospan') and pool[ty] and R.random()<.6:
            b,m=R.choice(pool[ty]); o=R.randrange(m+1); l=R.randrange(m-o+1); A.append(f'b{b}+{o},{l}'); continue
        L.append(f'{c}*b{i}=malloc({sz}*sizeof({c})+!{sz});'+''.join(f'b{i}[{j}]=({c})({vals(R,ty)});' for j in range(sz)))
        if k in('span','ospan'): pool[ty].append((i,sz))
        A.append(f'b{i}'+(f',{sz}' if k in('span','ospan') else ''))
    return '{'+''.join(L)+f'x_{n}('+','.join(A)+');}'
def sh(a,**k):
    try: return subprocess.run(a,capture_output=True,text=True,errors='replace',timeout=300,**k)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a,99,'','timeout')
def code(q): m=re.search(r'\[([\w-]+)\]',q.stderr); return 'OK' if not q.returncode else 'CRASH' if q.returncode<0 or 'P3-INTERNAL' in q.stderr else m.group(1) if m else q.stderr[-80:]
def unit(K,seed,N,name,t):
    out=[]; fs=list(funcs(t))
    if not fs: return out
    with tempfile.TemporaryDirectory() as d:
        def emit(sel):
            open(d+'/x.nl','w').write(export(t,sel)); return code(sh([K,'--emit-c-library',d+'/x',d+'/x.nl']))
        groups=[fs] if emit(fs)=='OK' else [[f] for f in fs]
        for sel in groups:
            c=emit(sel); chk=code(sh([K,'--check',d+'/x.nl'])); out+=[(c,name,f[2]) for f in sel]
            if (c=='OK')!=(chk=='OK'): out.append(('CHECK '+chk+' / LIB '+c,name,sel[0][2]))
            if c!='OK': continue
            R=random.Random(f'{seed}{name}{sel[0][2]}'); cs=[call(R,f[2],f[3]) for f in sel for _ in range(N)]
            open(d+'/m.c','w').write('#include "x.h"\n#include <stdlib.h>\n#include <stdio.h>\n#include <unistd.h>\n#include <sys/wait.h>\n#include <sys/resource.h>\n#define T(i,B) {int s;if(!fork()){alarm(1);freopen("/dev/null","w",stdout);dup2(1,1);B _exit(0);}wait(&s);printf("%d %d\\n",i,WIFEXITED(s)?WEXITSTATUS(s):-WTERMSIG(s));fflush(stdout);}\nint main(void){setvbuf(stdout,0,_IONBF,0);\n'+''.join(f'T({i},{b})\n' for i,b in enumerate(cs))+'}\n')
            g=sh(['gcc-14','-std=gnu17','-O1','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/m.c',d+'/x.c','-o',d+'/m'])
            if g.returncode: out.append(('CC '+g.stderr[:200],name,sel[0][2])); continue
            q=sh([d+'/m'],env={'ASAN_OPTIONS':'exitcode=77:detect_leaks=0:allocator_may_return_null=1','UBSAN_OPTIONS':'exitcode=77'})
            for l in q.stdout.split('\n'):
                if not l: continue
                i,s=map(int,l.split()); out.append(('run '+str(s),name,cs[i] if s==77 else ''))
                if s==77: out.append(('!!!',name,cs[i]+' '+q.stderr[:300]))
    return out
if __name__=='__main__':
    K,seed,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); F=sys.argv[4:]
    if F==['-']: F=sys.stdin.read().split()
    C=collections.Counter(); ex={}; t0=time.time(); SEC=float(os.environ.get('SEC','1e9'))
    def one(f): return unit(K,seed,N,f,open(f,errors='replace').read()) if time.time()-t0<SEC else [('skipped',f,'')]
    with ThreadPoolExecutor(4) as e:
        for r in e.map(one,F):
            for k,n,x in r:
                C[k]+=1; ex.setdefault(k,(n,x[:300]))
                if k=='!!!' or k.startswith(('CHECK','CC','CRASH')): print(k,n,x[:700],flush=True)
    for k,v in C.most_common(): print(v,k,ex[k] if not k.startswith('run') else '')
