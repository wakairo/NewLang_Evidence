# 2つのコンパイラが、判定・診断の全文・生成Cまで同じか。違いは0件でなければならない（#2545 の有る／無し）。
#   python3 same.py 古い 新しい 組 [開始 終了]     組：memo loopret / 乱数：crand ownrand looprand loopmut bounds / corpus（開始=i 終了=n コンパイラの元は SRC=）
import sys,os,subprocess,re,tempfile,random
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
for d in('f2535','f2528','f2516'): sys.path.insert(0,f'{H}/../{d}')
sys.path.insert(0,H)
def items(s,a,b):
    if s=='memo': import memo; return list(memo.S.items())
    if s=='loopret': import loopret; return list(loopret.S.items())
    if s=='crand': import crand; return [(i,crand.make(i)[0]) for i in range(a,b)]+[(f'{i}b{j}',t) for i in range(a,b) for j,(u,t) in enumerate(crand.make(i)[1][:2])]
    if s=='ownrand': import ownrand,owner; return [(i,owner.D1+ownrand.one(i)[0]+'fn main() -> unit { unit }\n') for i in range(a,b)]
    if s=='looprand': import loopret; return [(i,loopret.DD+loopret.one(i)[0]+'fn main() -> unit { unit }\n') for i in range(a,b)]
    if s in('loopmut','loops13'):
        import loops13,loopmut13
        return [(i,loopmut13.gen(i)) for i in range(a,b)]
    if s=='bounds': import bounds; return [(f'{i}.{j}',t) for i in range(a,b) for j,(_,t,_v) in enumerate(bounds.pair(i))]
    src=os.environ['SRC']; F=[f for f in subprocess.run(['git','-C',src,'ls-files'],capture_output=True,text=True).stdout.split('\n') if f.endswith(('.nl','.pank'))][a::b]
    return [(f,open(src+'/'+f,errors='replace').read()) for f in F]
def look(k,t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); q=subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,text=True,timeout=300); C=''
        if q.returncode==0 and 'extern(c' not in t:
            e=subprocess.run([k,*(['--emit-c-library','u'] if 'export(c)' in t else ['--emit-c17-to','o.c']),'i.nl'],cwd=d,capture_output=True,text=True,timeout=300)
            C=e.stderr+''.join(open(f'{d}/{f}').read() for f in('o.c','u.c') if os.path.exists(f'{d}/{f}')); C=re.sub(r'[0-9a-f]{40,}','',C)
        return q.returncode,q.stderr,C
if __name__=='__main__':
    A,B,s=sys.argv[1:4]; a,b=(int(x) for x in (sys.argv[4:6] or (0,0))); L=items(s,a,b); n=0
    with ThreadPoolExecutor(4) as e:
        for (i,t),x,y in zip(L,e.map(lambda q:look(A,q[1]),L),e.map(lambda q:look(B,q[1]),L)):
            if x!=y: n+=1; print('!!!',i,x[:2],y[:2],'' if x[2]==y[2] else 'C differs') if n<=20 else None
    print(s,a,b,len(L),'differences',n)
