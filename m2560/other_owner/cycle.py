"""cycle.py NEWLANGC: 互いを指す2つのノードから片方を選ぶ。正しい例は c の真偽とも ASan/UBSan で動かす。"""
import re,subprocess,sys
C=sys.argv[1]
O='Option<ptr<Node>>'
H=f'struct Node {{ v: u8, next: {O} }}\nstruct Own {{ p: ptr<Node>, a: Allocation, d: LifetimeDomain }}\n'
def end(o,n): return f'let Own {{ p: p{n}, a: a{n}, d: d{n} }} = {o}; let e{n} = loan_exclusive_read(d{n}) {{ |z| destroy(p{n}, z) }}; let r{n} = erase_slot<Node>(e{n}); finalize_domain(d{n}); deallocate(a{n}, r{n});'
END='fn end(o: Own) -> unit { '+end('o',1)[:-1]+' }\n'
PICK='fn pick(x: Own, y: Own, c: bool) -> Own { if (c) { end(y); x } else { end(x); y } }\n'
def raw(g,v,n): return f'let OneBacking {{ allocation: a{n}, raw: r{n} }} = {g}; let e{n} = into_slot<Node>(r{n}); let d{n} = lifetime_domain(); let p{n} = loan_read(d{n}) {{ |s| initialize(e{n}, Node {{ v: u8({v}), next: {O}::None }}, s) }};'
def link(p,d,to): return f'let t{p}{to} = loan_read({d}) {{ |s| let r = ref_from_ptr(write, {p}, s); replace(r@next, {O}::Some({to})) }};'
own='let x = Own { p: p1, a: a1, d: d1 }; let y = Own { p: p2, a: a2, d: d2 };'
def two(links,b): return H+END+PICK+'fn go(c: bool, n: u8) -> u8 { match try_allocate_one<Node>() { None => { n }, Some(g1) => { match try_allocate_one<Node>() { None => { let OneBacking { allocation, raw } = g1; deallocate(allocation, raw); n }, Some(g2) => { '+raw('g1',10,1)+raw('g2',20,2)+links+own+b+' }, } }, } }\n'
CY=link('p1','d1','p2')+link('p2','d2','p1')
SELF=link('p1','d1','p1')+link('p2','d2','p2')
ONE=link('p1','d1','p2')
P='let o = pick(x, y, c); '
INL='let o = if (c) { '+end('y',3)+' x } else { '+end('x',4)+' y }; '
A='let Own { p: p5, a: a5, d: d5 } = o; '
Z=' let e5 = loan_exclusive_read(d5) { |z| destroy(p5, z) }; let r5 = erase_slot<Node>(e5); finalize_domain(d5); deallocate(a5, r5); '
V='let v = loan_read(d5) { |s| let r = ref_from_ptr(read, p5, s); read(r@v) }; '
W='let v = loan_read(d5) { |s| let r = ref_from_ptr(write, p5, s); replace(r@v, u8(7)) }; '
N='let q = loan_read(d5) { |s| let r = ref_from_ptr(read, p5, s); read(r@next) }; '
CUT='let q = loan_read(d5) { |s| let r = ref_from_ptr(write, p5, s); replace(r@next, '+O+'::None) }; '
F='let v = match q { None => { u8(0) }, Some(t) => { loan_read(d5) { |s| let r = ref_from_ptr(read, t, s); read(r@v) } }, }; '
D='let v = match q { None => { u8(0) }, Some(t) => { n }, }; '
WANT={'選んだ方の値を読む':(10,20),'選んだ方の値を書く':(10,20),'選び、値を読む':(10,20),'直して使う':(10,20),'（たどらない）':(3,4),'書く':(10,20),'たどる腕を書く':(0,0),'選んだ方のnextをたどる':(10,20),'両方生きている間にnextをたどる':(20,20),'選んで、片付ける':(3,4)}
X=[
('互いを指す：選んで、片付ける',1,two(CY,P+'end(o); n')),
('互いを指す：選んだ方の値を読む',1,two(CY,P+A+V+Z+'v')),
('互いを指す：選んだ方の値を書く',1,two(CY,P+A+W+Z+'v')),
('互いを指す：その場のifで選び、値を読む',1,two(CY,INL+A+V+Z+'v')),
('互いを指す：nextを写すだけ（たどらない）',1,two(CY,P+A+N+D+Z+'v')),
('互いを指す：nextをNoneに直して使う',1,two(CY,P+A+CUT+V+Z+'v')),
('互いを指す：nextをNoneに直してから、たどる腕を書く',1,two(CY,P+A+CUT.replace('let q','let old')+N+F+Z+'v')),
('片方だけ指す：選んだ方の値を読む',1,two(ONE,P+A+V+Z+'v')),
('自分を指す：選んだ方のnextをたどる',1,two(SELF,P+A+N+F+Z+'v')),
('互いを指す：選んだ方のnextをたどる',0,two(CY,P+A+N+F+Z+'v')),
('互いを指す：その場のifで選び、nextをたどる',0,two(CY,INL+A+N+F+Z+'v')),
('互いを指す：定数trueで選び、nextをたどる',0,two(CY,P.replace(', c)',', true)')+A+N+F+Z+'v')),
('片方だけ指す：選んだ方のnextをたどる',0,two(ONE,P+A+N+F+Z+'v')),
('互いを指す：nextの先を片付ける',0,two(CY,P+A+N+'let v = match q { None => { u8(0) }, Some(t) => { let e = loan_exclusive_read(d5) { |z| destroy(t, z) }; let w = initialize; n }, }; '+Z+'v')),
('互いを指す：nextの先を、自分の持ち主として片付ける',0,two(CY,P+A+N+'match q { None => { end(Own { p: p5, a: a5, d: d5 }); n }, Some(t) => { end(Own { p: t, a: a5, d: d5 }); n }, }')),
('互いを指す：選ぶ前のp2で、残った持ち主を片付ける',0,two(CY,P+A+'end(Own { p: p2, a: a5, d: d5 }); n')),
('互いを指す：xを終えた腕でyのnextをたどって返す',0,two(CY,'let v = if (c) { end(x); let Own { p: p5, a: a5, d: d5 } = y; '+N+F+Z+'v } else { end(y); end(x); n }; v')),
('選ばず：両方生きている間にnextをたどる',1,two(CY,'let Own { p: p5, a: a5, d: d5 } = x; let Own { p: p6, a: a6, d: d6 } = y; '+N+F.replace('loan_read(d5)','loan_read(d6)')+Z+'end(Own { p: p6, a: a6, d: d6 }); v')),
]
for n,good,t in X:
    w=next((WANT[k] for k in sorted(WANT,key=len,reverse=True) if n.endswith(k)),None) if good else None
    if good: assert w,n
    ck=f' assert(x == u8({w[0]})); assert(y == u8({w[1]}));' if w else ''
    open('a.nl','w').write(t+'fn main() -> unit { let x = go(true, u8(3)); let y = go(false, u8(4));'+ck+' unit }\n')
    q=subprocess.run([C,'--check','a.nl'],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]: (.*)',q.stdout+q.stderr); r='受理' if not q.returncode else m[0]
    if not q.returncode:
        q=subprocess.run([C,'--emit-c17-to','a.c','a.nl'],capture_output=True,text=True)
        g=subprocess.run('gcc-14 -std=c17 -fsanitize=address,undefined -fno-sanitize-recover=all a.c -o a && ./a',shell=True,capture_output=True,text=True) if not q.returncode else q
        r+='、実行も正しい' if not g.returncode and not g.stderr else '、実行で失敗 '+(g.stderr+g.stdout)[:300]
    print('正' if good else '誤',n,r,sep='\t',flush=True)
