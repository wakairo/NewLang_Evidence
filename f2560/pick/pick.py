"""2つの持ち主の片方を選ぶ形（#2560、issuecomment-8119178097）の審査の例。
互いを指すノード、貸したままの選択、くり返しの選択。`悪い` は、受理したら終わったノードに触る形。
受理した物は、条件の全部の組をCで動かし、ASanとUBSanで見る。
使い方: python3 pick.py newlangc [--list]"""
import sys,os,re,subprocess,tempfile,itertools,collections
from concurrent.futures import ThreadPoolExecutor
O='Option<ptr<Node>>'
H=f'struct Node {{ next: {O}, v: u8 }}\nstruct Own {{ p: ptr<Node>, a: Allocation, d: LifetimeDomain }}\nstruct Bare {{ p: ptr<Node>, a: Allocation }}\n'
def end(o,n): return f'let Own {{ p: p{n}, a: a{n}, d: d{n} }} = {o}; {fin(n)}'
def fin(n,p=None): return f'let e{n} = loan_exclusive_read(d{n}) {{ |z| destroy({p or f"p{n}"}, z) }}; let r{n} = erase_slot<Node>(e{n}); finalize_domain(d{n}); deallocate(a{n}, r{n}); '
def make(i,v,shared=False):
    dom='' if shared else f'let d{i} = lifetime_domain(); '; D='d' if shared else f'd{i}'
    own=f'Bare {{ p: p{i}, a: a{i} }}' if shared else f'Own {{ p: p{i}, a: a{i}, d: d{i} }}'
    return f'let OneBacking {{ allocation: a{i}, raw: r{i} }} = g{i}; let e{i} = into_slot<Node>(r{i}); {dom}let p{i} = loan_read({D}) {{ |s| initialize(e{i}, Node {{ next: {O}::None, v: u8({v}) }}, s) }}; ',f'let {"_xyz"[i]} = {own}; '
def link(i,j,D): return f'let old{i}{j} = loan_read({D}) {{ |s| let r = ref_from_ptr(write, p{i}, s); replace(r@next, {O}::Some(p{j})) }}; '
def alloc(k,body):
    t=body
    for i in range(k,0,-1):
        rel=''.join(f'let OneBacking {{ allocation: b{j}, raw: w{j} }} = g{j}; deallocate(b{j}, w{j}); ' for j in range(1,i))
        t=f'match try_allocate_one<Node>() {{ None => {{ {rel}n }}, Some(g{i}) => {{ {t} }}, }}'
    return t
def prog(k,body,head=''): return H+head+f'fn go(c: bool, e: bool, n: u8) -> u8 {{ {alloc(k,body)} }}\nfn main() -> unit {{ let a = go(true, true, u8(3)); let b = go(true, false, u8(4)); let f = go(false, true, u8(5)); let g = go(false, false, u8(6)); unit }}\n'
PICK='fn pick(x: Own, y: Own, c: bool) -> Own { if (c) { '+end('y',3)+'x } else { '+end('x',4)+'y } }\n'
def rd(p,D,f='v',v='k'): return f'let {v} = loan_read({D}) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@{f}) }}; '
def wr(p,D,v='k'): return f'let {v} = loan_read({D}) {{ |s| let r = ref_from_ptr(write, {p}, s); replace(r@v, u8(9)) }}; '
def T():
    R=[]; add=lambda name,ok,t:R.append((name,ok,t))
    L={'互い':((1,2),(2,1)),'xだけがyを':((1,2),),'yだけがxを':((2,1),),'自分どうし':((1,1),(2,2)),'xは自分、yはx':((1,1),(2,1)),'無し':()}
    inl='let o = if (c) { '+end('y',3)+'x } else { '+end('x',4)+'y }; '
    cont=''.join(rd(f'p{i}',f'd{i}',v=f'k{i}') for i in(1,2))
    P={'その場':(inl,'',0),'関数':('let o = pick(x, y, c); ',PICK,0),'関数2段':('let o = pick2(x, y, c); ',PICK+'fn pick2(x: Own, y: Own, c: bool) -> Own { let o = pick(x, y, c); o }\n',0),
       '条件が定数':('let o = pick(x, y, true); ',PICK,0),'入替えて渡す':('let o = pick(y, x, c); ',PICK,0),'中身で選ぶ':(inl.replace('if (c)','if (k1 < k2)'),'',1),
       'いつもx':('let o = first(x, y); ','fn first(x: Own, y: Own) -> Own { '+end('y',3)+'x }\n',2)}
    op='let Own { p: p5, a: a5, d: d5 } = o; '
    U={ # 使い方: (文, 相手へのポインタに触るか)
     '自分を読む':(rd('p5','d5')+fin(5),0),'自分に書く':(wr('p5','d5')+fin(5),0),'触らず解放':(fin(5),0),
     'nextを読むだけ':(rd('p5','d5','next','q')+fin(5),0),'nextをNoneに直す':(f'let q = loan_read(d5) {{ |s| let r = ref_from_ptr(write, p5, s); replace(r@next, {O}::None) }}; '+fin(5),0),
     'nextの先を読む':(rd('p5','d5','next','q')+'match q { None => { unit }, Some(t) => { '+rd('t','d5')+'unit }, }; '+fin(5),1),
     'nextの先に書く':(rd('p5','d5','next','q')+'match q { None => { unit }, Some(t) => { '+wr('t','d5')+'unit }, }; '+fin(5),1),
     'nextの先を、1つの貸出しで読む':('let k = loan_read(d5) { |s| let r = ref_from_ptr(read, p5, s); let q = read(r@next); match q { None => { u8(0) }, Some(t) => { let u = ref_from_ptr(read, t, s); read(u@v) }, } }; '+fin(5),1),
     'nextの先を終える':(rd('p5','d5','next','q')+'match q { None => { '+fin(5)+'n }, Some(t) => { '+fin(5,'t')+'n }, }; ',1),
     '古いp1を読む':(rd('p1','d5')+fin(5),2),'古いp2を読む':(rd('p2','d5')+fin(5),2),'古いp1で終える':(fin(5,'p1'),2),
     '条件つきで古い方を読む':('if (c) { '+rd('p1','d5')+'unit } else { '+rd('p2','d5')+'unit }; '+fin(5),2)}
    for (ln,ls),(pn,(pk,hd,kind)),(un,(u,touch)) in itertools.product(L.items(),P.items(),U.items()):
        m1,o1=make(1,1); m2,o2=make(2,200)
        body=m1+m2+''.join(link(i,j,f'd{i}') for i,j in ls)+(cont if kind==1 else '')+o1+o2+pk+op+u+'n'
        add(f'{ln}/{pn}/{un}','悪い' if touch==1 and ln in('互い','xだけがyを','yだけがxを') and (kind,ln)!=(2,'yだけがxを') else '良い' if not touch else '動かして見る',prog(2,body,hd))
    # 1つの LifetimeDomain に2つのノード。終わった方も、同じ印の下
    F=lambda n,p=None:f'let e{n} = loan_exclusive_read(d) {{ |z| destroy({p or f"p{n}"}, z) }}; let r{n} = erase_slot<Node>(e{n}); deallocate(a{n}, r{n}); '
    be=lambda o,n:f'let Bare {{ p: p{n}, a: a{n} }} = {o}; '+F(n)
    sp='let o = if (c) { '+be('y',3)+'x } else { '+be('x',4)+'y }; let Bare { p: p5, a: a5 } = o; '
    for (ln,ls),(un,(u,touch)) in itertools.product(L.items(),U.items()):
        m1,o1=make(1,1,1); m2,o2=make(2,200,1)
        u=u.replace(fin(5),F(5)).replace(fin(5,'t'),F(5,'t')).replace(fin(5,'p1'),F(5,'p1')).replace('d5','d')
        add(f'印1つ/{ln}/{un}','悪い' if touch==1 and ln in('互い','xだけがyを','yだけがxを') else '良い' if not touch else '動かして見る',prog(2,'let d = lifetime_domain(); '+m1+m2+''.join(link(i,j,'d') for i,j in ls)+o1+o2+sp+u+'finalize_domain(d); n'))
    # 貸したまま選ぶ
    m1,o1=make(1,1); m2,o2=make(2,200); B=m1+m2+o1+o2; Z=op+rd('p5','d5')+fin(5)+'n'
    for w in('x','y'):
        i={'x':1,'y':2}[w]
        for nm,ln in(('読み','loan_read'),('書き','loan_write')):
            add(f'貸出し/{w}を{nm}で貸したまま選ぶ','悪い',prog(2,B+f'let o = {ln}({w}) {{ |h| pick(x, y, c) }}; '+Z,PICK))
            add(f'貸出し/{w}を{nm}で貸したままその場で選ぶ','悪い',prog(2,B+f'let o = {ln}({w}) {{ |h| if (c) {{ '+end('y',3)+'x } else { '+end('x',4)+'y } }; '+Z))
            add(f'貸出し/{w}を{nm}で貸し、返した後に選ぶ','良い',prog(2,B+f'let u = {ln}({w}) {{ |h| u8(1) }}; let o = pick(x, y, c); '+Z,PICK))
        add(f'貸出し/{w}の印を貸したまま選ぶ','悪い',prog(2,B+f'let o = loan_read({w}@d) {{ |s| pick(x, y, c) }}; '+Z,PICK))
        add(f'貸出し/{w}の中身のrefを持って選ぶ','悪い',prog(2,m1+m2+f'let k = loan_read(d{i}) {{ |s| let r = ref_from_ptr(read, p{i}, s); '+o1+o2+'let o = pick(x, y, c); let k = read(r@v); let u = end(o); k }; n',PICK+'fn end(o: Own) -> unit { '+end('o',5)+'unit }\n'))
        add(f'貸出し/{w}の中身を読み、返した後に選ぶ','良い',prog(2,m1+m2+rd(f'p{i}',f'd{i}','v','k0')+o1+o2+'let o = pick(x, y, c); '+Z,PICK))
        add(f'貸出し/選んだ後にoの印を貸したまま、もう1つと選ぶ/{w}','悪い',prog(3,B+''.join(make(3,77))+'let o = pick(x, y, c); let o2 = loan_read(o@d) { |s| pick(o, z, e) }; '+Z.replace('= o;','= o2;'),PICK))
    # もう一度選ぶ
    m3,o3=make(3,77)
    for (ln,ls) in {'輪':((1,2),(2,3),(3,1)),'xyが互い':((1,2),(2,1)),'zがxを':((3,1),),'xがzを':((1,3),),'無し':()}.items():
      for sh,two in {'(xy)z':'let o0 = pick(x, y, c); @let o = pick(o0, z, e); ','z(xy)':'let o0 = pick(x, y, c); @let o = pick(z, o0, e); ','x(yz)':'let o0 = pick(y, z, c); @let o = pick(x, o0, e); ','同じ条件':'let o0 = pick(x, y, c); @let o = pick(o0, z, c); ','関数3つ':'let o = pick3(x, y, z, c, e); ',
        'その場':'let o0 = if (c) { '+end('y',3)+'x } else { '+end('x',4)+'y }; @let o = if (e) { '+end('z',6)+'o0 } else { '+end('o0',7)+'z }; '}.items():
        hd=PICK+'fn pick3(x: Own, y: Own, z: Own, c: bool, e: bool) -> Own { let q = pick(x, y, c); pick(q, z, e) }\n'
        for un,(u,touch) in {**U,'古いp3を読む':(rd('p3','d5')+fin(5),2),'古いp3で終える':(fin(5,'p3'),2)}.items():
            bad=touch==1 and ls
            add(f'2回/{ln}/{sh}/{un}','動かして見る' if touch else '良い',prog(3,m1+m2+m3+''.join(link(i,j,f'd{i}') for i,j in ls)+o1+o2+o3+two.replace('@','')+op+u+'n',hd))
        if '@' in two:
          for p in(1,2,3):   # 間の段で古いポインタを使う
            mid=f'let Own {{ p: p8, a: a8, d: d8 }} = o0; '+rd(f'p{p}','d8','v','m')+'let o1 = Own { p: p8, a: a8, d: d8 }; '
            add(f'2回/{ln}/{sh}/間でp{p}を読む','動かして見る',prog(3,m1+m2+m3+''.join(link(i,j,f'd{i}') for i,j in ls)+o1+o2+o3+two.replace('@',mid.replace('o1','oo')).replace('pick(o0, z','pick(oo, z').replace('z, o0','z, oo').replace('x, o0','x, oo').replace('{ o0 }','{ oo }').replace(' o0 } else',' oo } else').replace('= o0; let e7','= oo; let e7')+op+fin(5)+'n',hd))


    return R
def run(exe,item):
    name,ok,t=item
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); q=subprocess.run([exe,'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True,text=True)
        if q.returncode: m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return name,ok,m[1] if m else f'異常 {q.returncode}'
        g=subprocess.run('gcc-14 -std=c17 -w -g -fsanitize=address,undefined -fno-sanitize-recover=all a.c -o a',shell=True,cwd=d,capture_output=True,text=True)
        if g.returncode: return name,ok,'受理、Cが通らない'
        x=subprocess.run([d+'/a'],capture_output=True,text=True); m=re.search(r'AddressSanitizer: ([\w-]+)|LeakSanitizer|runtime error: (.*)',x.stderr)
        return name,ok,'受理、動く' if not x.returncode else f'受理、壊れる {m[0][:60] if m else x.returncode}'
if __name__=='__main__':
    c=collections.Counter(); w='--write' in sys.argv; path=os.path.dirname(os.path.abspath(__file__))+'/pick.tsv'; old={} if w or not os.path.exists(path) else dict(l.rstrip('\n').rsplit('\t',1) for l in open(path)); out=[]
    with ThreadPoolExecutor(4) as ex:
        for name,ok,r in ex.map(lambda i:run(sys.argv[1],i),T()):
            a=r.startswith('受理'); f='壊れる' in r or '通らない' in r or '異常' in r or (a and ok=='悪い'); c[ok,('受理' if a else r)]+=1
            if f: c['!!! 誤受理']+=1; print('!!!',name,ok,r,flush=True)
            if name in old and (old[name].startswith('受理'))!=a: c['固定と違う']+=1; print('違う',name,old[name],r)
            out.append(f'{name}\t{r}\n')
            if '--list' in sys.argv: print(ok,name,r)
    if w: open(path,'w').writelines(out)
    for k,v in sorted(c.items(),key=str): print(v,k)
