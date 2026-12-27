# 1つの式に演算子を2つ以上並べる形と `!`（#2560）の審査の例。実装を見る前に固定した。
#   python3 ops.py newlangc [開始 終了]     並べた形を、項を全部 { } で囲んだ形と比べる。既定は 0 3000
#   python3 ops.py --main newlangc --write  全部囲んだ形の答えを ops.tsv に固定する（main は今もこの形を受ける）
#   python3 ops.py --wrong                  読み方を間違えた時に、違いの出る例の数（コンパイラは要らない）
# 正しい答え：並べた形は、囲んだ形と同じ合否、同じ符号。受理した物は、どの入力でも前提を破らず（自分の実行器で全部の組を試す）、Cで動かした値と、呼出しの順も合う（RUN=1）。
import sys,random,itertools,subprocess,tempfile,os,re,collections
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
SPEC=[['||'],['&&'],['==','!=','<','<=','>','>='],['<<','>>'],['+','-'],['*','/','%']]   # 弱い順。shift と算術は { } が要るので、間の順は出ない
LV={o:i for i,l in enumerate(SPEC) for o in l}; CMP=SPEC[2]; AR=SPEC[4]+SPEC[5]; SH=SPEC[3]
V={'a':[0,1,2,7,200,255],'b':[0,1,2,7,200,255],'c':[0,1,3,255],'p':[0,1],'q':[0,1]}
# 木：('v',名前) ('n',数) ('k',番号,木) 呼出し ('!',木) (演算子,左,右)
def num(r,d,calls):
    if d<=0 or r.random()<.25:
        x=('v',r.choice('aabbc')) if r.random()<.7 else ('n',r.choice([0,1,2,3,100])); return ('k',r.randrange(1,9),x) if calls and r.random()<.3 else x
    if r.random()<.5:   # 前提が成り立つ形
        x,y=num(r,d-1,calls),num(r,d-2,calls); k=r.choice([2,3,7]); return r.choice([('/',x,('n',k)),('%',x,('n',k)),('+',('%',x,('n',k)),('/',y,('n',2))),('*',('%',x,('n',k)),('%',y,('n',k))),('+',('*',('%',x,('n',k)),('n',2)),('%',y,('n',k))),('-',('n',100),('%',x,('n',k)))])
    if r.random()<.08: return (r.choice(SH),num(r,d-1,calls),('s',r.randrange(0,8)))
    return (r.choice(['+','+','-','-','*','/','%']),num(r,d-1,calls),num(r,d-1,calls))
def boo(r,d,calls):
    if d<=0 or r.random()<.12: return ('v',r.choice('pq'))
    x=r.random()
    if x<.1: return ('!',boo(r,d-1,calls))
    if x<.45: return (r.choice(CMP),num(r,d-1,calls),num(r,d-1,calls))
    if x<.62:   # 守りの後で使う
        v=r.choice('abc'); w=r.choice('abc'); g,u=r.choice([(('!=',('v',v),('n',0)),(r.choice('/%'),('v',w),('v',v))),(('<=',('v',v),('v',w)),('-',('v',w),('v',v))),(('<',('v',v),('n',100)),('+',('v',v),('n',100)))])
        o=r.choice(['&&','&&','||']); g=('!',g) if o=='||' else g; e=(r.choice(CMP),u,num(r,d-2,calls)); return (o,g,e) if r.random()<.8 else (o,e,g)
    return (r.choice(['&&','||']),boo(r,d-1,calls),boo(r,d-1,calls))
def size(t): return 1+sum(size(x) for x in t[1:] if isinstance(x,tuple))
class Bad(Exception): pass
def ev(t,e,log,mid):
    o=t[0]
    if o=='v': return e[t[1]]
    if o in'ns': return t[1]
    if o=='k': v=ev(t[2],e,log,mid); log.append(t[1]); return v
    if o=='!': return 1-ev(t[1],e,log,mid)
    a=ev(t[1],e,log,mid)
    if o=='&&': return ev(t[2],e,log,mid) if a else 0
    if o=='||': return 1 if a else ev(t[2],e,log,mid)
    b=ev(t[2],e,log,mid)
    if o in CMP: return int({'==':a==b,'!=':a!=b,'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b}[o])
    if o=='<<': return a<<b&255
    if o=='>>': return a>>b
    if o in'/%' and not b: raise Bad
    v={'+':a+b,'-':a-b,'*':a*b,'/':a//b if b else 0,'%':a%b if b else 0}[o]
    if not 0<=v<=255: mid.append(v)
    if mid and not LAX: raise Bad
    return v
LAX=False
def atom(t):
    o=t[0]; return t[1] if o=='v' else f'u8({t[1]})' if o=='n' else f'usize({t[1]})' if o=='s' else f'say(l, u8({t[1]}), {full(t[2])})'
MAIN=False   # main は `!` をまだ受けないので、if に開く
def full(t):   # 項を全部囲む
    if t[0] in'vnsk': return atom(t)
    w=lambda x:atom(x) if x[0] in'vnsk' else '{ '+full(x)+' }'
    if t[0]=='!': return f'if ({full(t[1])}) {{ false }} else {{ true }}' if MAIN else '!'+w(t[1])
    return f'{w(t[1])} {t[0]} {w(t[2])}'
def flat(t,r=None):   # 要る所だけ囲む。r があれば、要らない所もたまに囲む
    o=t[0]
    if o in'vnsk': return atom(t)
    if o=='!': return '!'+(flat(t[1]) if t[1][0] in'vnsk' else '{ '+flat(t[1],r)+' }')
    def side(x,right):
        if x[0] in'vnsk!': return flat(x,r)
        k,m=LV[x[0]],LV[o]
        need=k<m or (o in CMP and x[0] in CMP) or (k==m and right and o not in('&&','||')) or (o in SH and x[0] in AR+SH) or (x[0] in SH and o in AR)
        return '{ '+flat(x,r)+' }' if need or r and r.random()<.1 else flat(x,r)
    return f'{side(t[1],0)} {o} {side(t[2],1)}'
TOK=re.compile(r'say\(l, u8\(\d+\), (?:u8\(\d+\)|\w)\)|(?:u8|usize)\(\d+\)|\w+|<<|>>|&&|\|\||[=!<>]=|[-+*/%<>!{}]')
def parse(s,levels,right=()):   # 決めた順で読む。間違えた順でも読める
    ts=TOK.findall(s); i=[0]; lv={o:k for k,l in enumerate(levels) for o in l}
    def prim():
        t=ts[i[0]]; i[0]+=1
        if t=='{': x=go(0); i[0]+=1; return x
        if t=='!': return ('!',go(lv['!']) if '!' in lv else prim())
        m=re.match(r'say\(l, u8\((\d+)\), (.*)\)$',t)
        if m: return ('k',int(m[1]),parse(m[2],levels))
        m=re.match(r'(u8|usize)\((\d+)\)',t); return (('n' if m[1]=='u8' else 's'),int(m[2])) if m else ('v',t)
    def go(k):
        x=prim()
        while i[0]<len(ts) and ts[i[0]] in lv and lv[ts[i[0]]]>=k: o=ts[i[0]]; i[0]+=1; x=(o,x,go(lv[o]+(o not in right)))
        return x
    return go(0)
def norm(t):   # && と || は、並べた時に左右どちらから結びついても同じ
    if t[0] in'vnsk': return t
    if t[0]=='!': return('!',norm(t[1]))
    a,b=norm(t[1]),norm(t[2])
    return norm((t[0],(t[0],a,b[1]),b[2])) if t[0] in('&&','||') and b[0]==t[0] else (t[0],a,b)
def make(i):
    r=random.Random(i); calls=r.random()<.3; bo=r.random()<.7
    while 1:
        t=boo(r,4,calls) if bo else num(r,3,calls); n=len(re.findall(r'&&|\|\||<<|>>|[=!<>]=| [-+*/%<>] ',flat(t)))
        use=r.choice(['','/','-']) if bo else ''
        if 2<=n<=8 and flat(t)!=full(t) and (i%2 or breaks(t,use) is None): break   # 偶数の種は、前提を破る入力が無い物
    return t,use,flat(t,r),calls
SAY='fn say(l: ref<write,u64>, k: u8, v: u8) -> u8 { let o = read(l); store(l, { { o % u64(10000000) } * u64(10) } + u64(k)); v }\n'
def prog(e,t,use):
    b=t[0] in('&&','||','!') or t[0] in CMP or t in(('v','p'),('v','q'))
    body=f'if ({e}) {{ {"u8(100) / b" if use=="/" else "a - c" if use=="-" else "u8(1)"} }} else {{ u8(0) }}' if b else e
    return SAY+f'fn f(l: ref<write,u64>, a: u8, b: u8, c: u8, p: bool, q: bool) -> u8 {{ {body} }}\nexport(c) fn go(a: u8, b: u8, c: u8, p: u8, q: u8) -> u64 {{ let l = u64(0); let v = loan_write(l) {{ |x| f(x, a, b, c, p == u8(1), q == u8(1)) }}; {{ {{ l % u64(1000000000) }} * u64(256) }} + u64(v) }}\nfn main() -> unit {{ unit }}\n'
def envs(): return (dict(zip(V,x)) for x in itertools.product(*V.values()))
def value(t,use,e,log):
    m=[]; v=ev(t,e,log,m); b=t[0] in('&&','||','!') or t[0] in CMP or t in(('v','p'),('v','q'))
    if not b: return v
    if not v: return 0
    if use=='/':
        if not e['b']: raise Bad
        return 100//e['b']
    if use=='-':
        if e['a']<e['c']: raise Bad
        return e['a']-e['c']
    return 1
def breaks(t,use):
    for e in envs():
        try: value(t,use,e,[])
        except Bad: return e
def ck(k,s):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(s); q=subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,text=True); m=re.search(r'\[([\w-]+)\]',q.stderr); return 'OK' if not q.returncode else m[1] if m else f'?{q.returncode}'
def runc(k,s,t,use):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(s); q=subprocess.run([k,'--emit-c-library','u','i.nl'],cwd=d,capture_output=True,text=True)
        if q.returncode: return 'Cにならない '+q.stderr[:90]
        h=open(d+'/u.h').read(); m=re.search(r'uint64_t (\w+)\(',h); rows=[]
        for e in envs():
            lg=[]; v=value(t,use,e,lg); x=0
            for n in lg: x=x%10000000*10+n
            rows.append(f'{{{e["a"]},{e["b"]},{e["c"]},{e["p"]},{e["q"]},{v},{x}u}}')
        open(d+'/m.c','w').write('#include <stdio.h>\n#include <stdint.h>\n#include <stdbool.h>\n#include "u.h"\nstruct{uint8_t a,b,c;int p,q;uint8_t v;uint64_t x;}T[]={'+','.join(rows)+'};int main(void){for(unsigned i=0;i<sizeof T/sizeof*T;i++){uint64_t w='+m[1]+'(T[i].a,T[i].b,T[i].c,T[i].p,T[i].q),l=w/256;uint8_t v=w%256;if(v!=T[i].v||l!=T[i].x){printf("%u: %u/%u %llu/%llu\\n",i,v,T[i].v,(unsigned long long)l,(unsigned long long)T[i].x);return 1;}}return 0;}')
        q=subprocess.run('gcc-14 -std=c17 -w -O1 -fsanitize=undefined,address -fno-sanitize-recover=all u.c m.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); return '' if not q.returncode else (q.stdout+q.stderr)[:200]
WRONG={
'&& と || が同じ強さ':([['||','&&']]+SPEC[2:],()),'|| が && より強い':([['&&'],['||']]+SPEC[2:],()),
'引き算と割り算が右から':(SPEC,('+','-','*','/','%')),'+ と * が同じ強さ':(SPEC[:4]+[SPEC[4]+SPEC[5]],()),
'比較が && より弱い':([SPEC[0],SPEC[2],SPEC[1]]+SPEC[3:],()),'比較が + より強い':(SPEC[:2]+SPEC[4:]+[SPEC[3],SPEC[2]],()),
'! が && より弱い':([SPEC[0],['!']]+SPEC[1:],()),
}
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')]; path=H+'/ops.tsv'
    if '--wrong' in sys.argv:
        c=collections.Counter(); N=3000
        for i in range(N):
            t,use,s,_=make(i); assert norm(parse(s,SPEC))==norm(t),(i,s); br=breaks(t,use); g=lambda u,e:(lambda l:(value(u,use,e,l),l))([])
            LAX=True; late=0
            for e in envs():
                m=[]
                try: v=ev(t,e,[],m); late|=bool(m) and 0<=v<=255
                except Bad: pass
            LAX=False; c['途中の値だけがはみ出す入力がある']+=late
            for n,(lv,ri) in WRONG.items():
                u=parse(s,lv,ri)
                if norm(u)==norm(t): continue
                c[n+'：木が変わる']+=1; d=0
                for e in envs():
                    try: x=g(t,e)
                    except Bad: x='断る'
                    try: y=g(u,e)
                    except Exception: y='断る'
                    if x!=y: d=1; break
                c[n+'：答えも変わる']+=d
        for k,v in c.items(): print(k,v,'/',N)
        sys.exit()
    k=a[0]; lo,hi=(int(a[1]),int(a[2])) if len(a)>2 else (0,3000); w='--write' in sys.argv; main=MAIN='--main' in sys.argv; old={} if w else dict(l.rstrip('\n').split('\t')[:2] for l in open(path)); c=collections.Counter(); out=[]
    def one(i):
        t,use,s,calls=make(i); f=ck(k,prog(full(t),t,use)); g=f if main else ck(k,prog(s,t,use)); br=breaks(t,use); r=''
        if g=='OK' and br is None and os.environ.get('RUN'): r=runc(k,prog(full(t) if main else s,t,use),t,use)
        return i,s,f,g,br,r
    with ThreadPoolExecutor(4) as ex:
        for i,s,f,g,br,r in ex.map(one,range(lo,hi)):
            c['受理' if g=='OK' else '断る '+g]+=1; c['壊れる入力は無いのに断る']+=g!='OK' and br is None
            for x in(('誤受理',g=='OK' and br is not None),('囲んだ形と違う',f!=g),('固定した答えと違う',str(i) in old and old[str(i)]!=f),('Cの答え '+r,bool(r))):
                if x[1]: c['!!! '+x[0][:8]]+=1; print('!!!',i,x[0],f,g,br,s)
            out.append(f'{i}\t{f}\t{s}\n')
    if w: open(path,'w').writelines(out)
    print(k,dict(c))
