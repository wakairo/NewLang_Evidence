"""前提は全部成り立つのに、本体の検査が「先の分からない ptr」で断った呼出しについて、断った腕が本当に動かないかを、動かして確かめる。
断られた呼出しの呼び先を、その呼出しだけの写しに替え、断られた文を囲む腕の中身を assert(偽) にする。通った物を ASan で全部の入力と確保の失敗で動かす。
usage: deadrun35.py newlangc モジュール 初め 本数"""
import sys,re,subprocess,tempfile,collections
K,M,lo,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); sys.argv=['x',K]
import importlib,stage35,run
from concurrent.futures import ThreadPoolExecutor
P=importlib.import_module(M).prog; CODE='P3-UNKNOWN-PROVENANCE'
DRV=run.DRV.replace('go(q&1,q>>1)','go(q&1)')
def miss(t): return any('call' in x and x.get('passed') is False and not x.get('by_premises','?') for x in t[2])
def close(s,i):
    d=0
    for j in range(i,len(s)):
        d+=(s[j]=='{')-(s[j]=='}')
        if d==0: return j
def arm(l,c):   # 位置 c を囲む、いちばん内の腕の中身
    b=None
    for m in re.finditer(r'(None|Some\(\w+\)) => \{',l[:c]):
        e=close(l,m.end()-1)
        if e>c: b=(m.end(),e)
    return b
def one(s):
    t=P(s); r=stage35.one((s,t))
    if not miss(r): return None
    for it in range(25):
        q=subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True); E=q.stderr
        if not E: break
        if CODE not in E.split('\n')[0]: return s,'ほかの断り '+E.split('[')[1].split(']')[0],it
        pos=[(int(a),int(b)) for a,b in re.findall(r':(\d+):(\d+)-\d+:\d+: (?:error|note)',E)]; L=t.split('\n')
        isf=lambda p:re.match(r'fn f\w+\(',L[p[0]-1])
        F=[k for k in range(len(pos)) if isf(pos[k])]; A=[k for k in F if arm(L[pos[k][0]-1],pos[k][1]-1)]
        if not A: return s,'腕の外で断った',it
        top=max(F); i=min(A); add=[]   # i の腕を assert(偽) にし、そこまでの呼出しの道の関数を写しにする
        nm=lambda k:re.match(r'fn (\w+)',L[pos[k][0]-1])[1]
        def call(l,c,a,b):
            m=re.search(r'\b'+a+r'\(',l[c-1:])
            return l[:c-1+m.start()]+b+l[c-1+m.end()-1:]
        for k in range(i,top+1):
            l=L[pos[k][0]-1]; c=pos[k][1]; cp=f'k{it}x{k}'
            if k==i: a=arm(l,c-1); l=l[:a[0]]+' let kk = k0(); assert(kk); u8(1) '+l[a[1]:]
            else: l=call(l,c,nm(k-1),nm(k-1)+f'k{it}x{k-1}')
            add.append((pos[k][0]-1,l.replace(nm(k),nm(k)+cp,1)))
        cl,cc=pos[top+1]; L[cl-1]=call(L[cl-1],cc,nm(top),nm(top)+f'k{it}x{top}')
        for at,l in sorted(add,reverse=True): L.insert(at+1,l)
        t='\n'.join(L)
        if 'fn k0()' not in t: t=t.replace('\nfn f0(','\nfn k0() -> bool { u8(1) < u8(1) }\nfn f0(',1)
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.nl','w').write(t); l=subprocess.run([K,'--emit-c-library',d+'/x',d+'/x.nl'],capture_output=True,text=True)
        if l.returncode: return s,'Cにならない '+l.stderr[:120],it
        open(d+'/d.c','w').write(DRV); z=subprocess.run(['gcc-14','-g','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','x.c','d.c','-o','d'],cwd=d,capture_output=True,text=True)
        if z.returncode: return s,'組めない '+z.stderr[:200],it
        e=subprocess.run([d+'/d'],capture_output=True,text=True,timeout=120); return s,'動かない腕だった' if e.returncode==0 else '!!! 腕が動いた '+str(e.returncode),it
with ThreadPoolExecutor(4) as ex: R=[r for r in ex.map(one,range(lo,lo+n)) if r]
print(len(R),collections.Counter(r[1] for r in R)); [print(r) for r in R if r[1]!='動かない腕だった'][:10]
