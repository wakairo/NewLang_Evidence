"""統合の道を必ず通す、大きい乱数（条件5）。呼ばれる側が書き、呼ぶ側が古い値に頼る形。
python3 bigrun.py newlangc 本数 種 [基準]   newlangc は、統合の道で決めた時に標準エラーへ「@TOLD」と出す版（README）
同じ木をPythonで動かした答えを正解とし、(1) 誤りが起きる入力があるのに受理したら !!!、(2) 生成Cを動かして答えが違えば !!!"""
import sys,os,random,subprocess,tempfile,collections,re
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../f2596'); import toldfuzz as t
from toldfuzz import G,D,SIG,L,M,Bad,Ret,call
WIDE='let wm = hh(m); let wa = n < usize(5); let wb = wm < usize(3); let wc = if (wb) { wa } else { wb }; let wz = if (wc) { n + usize(1) } else { usize(0) }; ' if os.environ.get('WIDE') else ''   # 広い探し方でだけ通る関数にする
K=L+['d0','d1','v','r']
def program(seed):
    r=random.Random(seed); g=G(r); F=[]; T=D+('fn hh(n: usize) -> usize { n }\n' if WIDE else ''); nf=r.randint(5,7); g.new=lambda p='x':(setattr(g,'c',g.c+1),f'{p}_{g.c}')[1]
    for i in range(nf):
        o=g.stmts([],2,r.randint(1,3),[],False); fs=list(range(i))
        for w in range(3 if i else 0):       # どの関数も下の関数を何度も呼ぶ：本体を開くと、見る量が掛け算で増える
            o.append(('call',g.new(),i-1 if w<2 else r.choice(fs[-2:]),r.choice(['b','b','ap']),g.atom([]),g.atom([]),r.choice(['c','true','false'])))
        o+=g.stmts([],1,r.randint(1,2),fs,False)
        vs=[q[1] for q in o if q[0] in('read','getv','gete','mm','call')]; a=g.atom(vs); F.append((o,a))
        T+=f'fn f{i}({SIG}) -> usize {{ {WIDE if r.random()<.6 else ''}{g.text(o)}{g.tx(a)} }}\nfn g{i}(a: ref<write,P>, b: ref<write,P>, d: span<write,usize>, v: ref<write,V>, n: usize, m: usize, c: bool) -> usize {{ store(a@i, n); if (n < m) {{ n }} else {{ m }} }}\n'
    o=[('call',g.new(),nf-1,'b',g.atom([]),g.atom([]),'c')]
    for _ in range(r.randint(2,4)): o+=g.user(fs+[nf-1])
    vs=[q[1] for q in o if q[0] in('read','getv','gete','mm','call')]; a=g.atom(vs); F.append((o,a)); T+=f'fn top({SIG}) -> usize {{ {g.text(o)}{g.tx(a)} }}\n'
    T+='''export(c) fn go(x0: usize, x1: usize, x2: usize, x3: usize, x4: usize, l: usize, y0: usize, y1: usize, s: usize, n: usize, m: usize, c: bool, k: usize) -> usize {
match try_heap_array<usize>(l) { None => { usize(77) }, Some(h) => {
loan_write(h) { |hh| let d = array_span(hh); if (usize(0) < len(d)) { store(element(d, usize(0)), y0); } else { unit }; if (usize(1) < len(d)) { store(element(d, usize(1)), y1); } else { unit }; };
let p = P { i: x0, j: x1 }; let q = Q { p: p, k: x2 }; let b = P { i: x3, j: x4 }; let v = if (s == usize(0)) { V::B } else { V::A(s) };
let r = loan_write(h) { |hh| loan_write(q) { |a| loan_write(b) { |bb| loan_write(v) { |vv| top(a, bb, array_span(hh), vv, n, m, c) } } } };
let e0 = loan_read(h) { |hh| let d = array_span(hh); if (usize(0) < len(d)) { read(element(d, usize(0))) } else { usize(0) } };
let e1 = loan_read(h) { |hh| let d = array_span(hh); if (usize(1) < len(d)) { read(element(d, usize(1))) } else { usize(0) } };
let w = match v { A(z) => { z }, B => { usize(0) }, };
release_heap(h);
let qi = loan_read(q) { |w| let t = w@p; read(t@i) }; let qj = loan_read(q) { |w| let t = w@p; read(t@j) };
if (k == usize(0)) { qi } else { if (k == usize(1)) { qj } else { if (k == usize(2)) { q@k } else { if (k == usize(3)) { b@i } else { if (k == usize(4)) { b@j } else { if (k == usize(5)) { e0 } else { if (k == usize(6)) { e1 } else { if (k == usize(7)) { w } else { r } } } } } } } }
}, } }
'''
    return T,F,nf,r
def one(j):
    k,b,seed=j; T,F,nf,r=program(seed); X=[0,1,2,4,5,8,9,10,M-1,M]; bad=None; good=[]; at={l:l for l in L}
    for _ in range(400):
        st={l:r.choice(X) for l in L}; d=[r.choice(X) for _ in range(r.choice([0,1,2]))]; st['d']=list(d); v=r.choice(X); st['v']=v or None
        n,m,c=r.choice(X),r.choice(X),r.random()<.5; i=[st[l] for l in L]+[len(d)]+(d+[0,0])[:2]+[v,n,m,int(c)]
        try: x=call(F,'f',nf,st,at,n,m,c)
        except Bad: bad=i; break
        if len(good)<24: good.append((i,[st[l] for l in L]+(st['d']+[0,0])[:2]+[st['v'] or 0,x]))
    with tempfile.TemporaryDirectory() as h:
        f=h+'/p.nl'; open(f,'w').write(T)
        try: q=subprocess.run([k,'--check',f],capture_output=True,text=True,timeout=float(os.environ.get('LIMIT','3')))
        except subprocess.TimeoutExpired: return seed,3,False,None,None,'時間切れ（統合の道では通らず、本体を開いている）','',T
        told='@TOLD' in q.stderr or 'told result=0' in q.stderr; wide=q.stderr.count('told, wide passes=1')
        z=subprocess.run([b,'--check',f],capture_output=True).returncode if b else None; key=re.search(r'\[([^\]]+)\]',q.stderr); out=''
        if q.returncode==0 and not bad:
            e=subprocess.run([k,'--emit-c-library','go',f],capture_output=True,text=True,cwd=h)
            if e.returncode: out='Cにならない '+e.stderr[-150:]
            else:
                out,tc=native(h,open(h+'/go.c').read(),good); told=told and ('@TOLD' in e.stderr or 'told result=0' in e.stderr)
    return seed,q.returncode,told and (2 if wide else 1),z,bad,(key[1] if key else ''),out,T
def native(h,C,good):
    open(h+'/p.c','w').write(C+'\n#include <stdio.h>\nint main(void){static const size_t x[][12]={'+','.join('{'+','.join(f'{v}u' if v<2**31 else f'{v}ull' for v in i)+'}' for i,_ in good)+'};for(size_t i=0;i<sizeof x/sizeof*x;i++)for(size_t k=0;k<9;k++)printf("%zu\\n",go('+','.join(f'x[i][{a}]' for a in range(12))+',k));}\n')
    q=subprocess.run(['gcc-14','-O1','-fsanitize=address,undefined','-fno-sanitize-recover','-w','-o',h+'/p',h+'/p.c'],capture_output=True,text=True)
    if q.returncode: return 'Cが組めない '+q.stderr[:300],0
    q=subprocess.run([h+'/p'],capture_output=True,text=True,timeout=60)
    want=[v for _,w in good for v in w]; got=[int(x) for x in q.stdout.split()]
    return ('動いて同じ' if got==want and not q.returncode else f'!!! 答えが違う rc{q.returncode} {q.stderr[:200]} '+str([(i//9,i%9,a,b) for i,(a,b) in enumerate(zip(got,want)) if a!=b][:3])),0
if __name__=='__main__':
    k,N,s=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); b=sys.argv[4] if len(sys.argv)>4 else None; c=collections.Counter(); shown=0
    with ProcessPoolExecutor(4) as ex:
        for seed,rc,told,z,bad,key,out,T in ex.map(one,[(k,b,s+i) for i in range(N)],chunksize=4):
            w='' if rc else '統合の道、広い要約 ' if told==2 else '統合の道 ' if told else 'ほかの道 '
            a='!!! 誤受理' if rc==0 and bad else '受理、'+out.split(' rc')[0][:60] if rc==0 else '悪を断る' if bad else '良を断る '+key
            c[w+a]+=1
            if ('!!!' in a or '組めない' in a or 'ならない' in a) and shown<3: shown+=1; print(seed,a,out,bad); open(f'/tmp/w/clean/big-{seed}.nl','w').write(T)
            if b and rc==0 and z: c['基準は断る']+=1
            if b and rc and not z: c['基準だけ通す']+=1; print('失う',seed,key); open(f'/tmp/w/clean/lost-{seed}.nl','w').write(T)
    for x,y in sorted(c.items()): print(y,x)
