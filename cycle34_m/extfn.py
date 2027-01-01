"""外側のDomainの包みを関数の仮引数で受け取って選ぶ（§18.1e）。定義の仮定を、呼出しごとに確かめるか。使い方: extfn.py NEWLANGC"""
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/ext.py').read().split("for j in('if'")[0])
H0=HEAD; END1=lambda v,d:'let E { at: z1, mem: z2 } = '+v+'; let z3 = loan_exclusive_read('+d+') { |z| destroy(z1, z) }; deallocate(z2, erase_slot<Node>(z3)); '
def g(k,n,fns,call,d2='d1',d0='d1'):
    global HEAD
    h=H0%d2
    if d0!='d1': h=h.replace('loan_read(d1) { |s| initialize(s1','loan_read('+d0+') { |s| initialize(s1'); assert d0 in h
    print('-',k,n,'：',' / '.join(map(str,ask(N,h.replace('export(c)',fns+'export(c)')+call+TAIL,True))))
RB='let E { at: qa, mem: qm } = a; E { at: qa, mem: qm }'
DONE='let E { at, mem } = k; let v = '+rd('at','d')+'; let e = loan_exclusive_read(d) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); finalize_domain(d); v'
def pk(A,B,after=DONE,sig='d: LifetimeDomain',name='pk'): return f'fn {name}(a: E, b: E, {sig}, p: bool) -> u8 {{ let k = if (p) {{ {A} }} else {{ {B} }}; {after} }}\n'
SW=pk(END1('b','d')+RB,END1('a','d')+'b')
PL=pk(END1('b','d')+'a',END1('a','d')+'b')
for w,f in(('組み直す',SW),('そのまま',PL)):
    g('良',w+' 同じDomain',f,'let v = pk(a, b, d1, p); finalize_domain(d2); v ')
    g('悪',w+' bだけ別のDomain',f,'let v = pk(a, b, d1, p); finalize_domain(d2); v ','d2')
    g('悪',w+' aだけ別のDomain',f,'let v = pk(a, b, d1, p); finalize_domain(d2); v ','d1','d2')
    g('悪',w+' 両方とも渡さないDomain',f,'let v = pk(a, b, d1, p); finalize_domain(d2); v ','d2','d2')
    R='fn relay(a: E, b: E, d: LifetimeDomain, p: bool) -> u8 { pk(b, a, d, p) }\n'
    g('良',w+' 2段の呼出し',f+R,'let v = relay(a, b, d1, p); finalize_domain(d2); v ')
    g('悪',w+' 2段の呼出し、別のDomain',f+R,'let v = relay(a, b, d1, p); finalize_domain(d2); v ','d2')
    R2='fn relay3(a: E, b: E, d: LifetimeDomain, x: LifetimeDomain, p: bool) -> u8 { let v = pk(a, b, d, p); finalize_domain(x); v }\n'
    g('悪',w+' 2段、渡すDomainを取り違える',f+R2,'relay3(a, b, d2, d1, p) ')
    RC=f.replace('{ let k =','{ if (p) { return pk(b, a, d, false); } else { unit }; let k =',1)
    g('測',w+' 再帰',RC,'let v = pk(a, b, d1, p); finalize_domain(d2); v ')
    g('悪',w+' 再帰、別のDomain',RC,'let v = pk(a, b, d1, p); finalize_domain(d2); v ','d2')
    g('悪',w+' 片方の枝だけで呼ぶ、別のDomain',f,'if (p) { let v = pk(a, b, d1, p); finalize_domain(d2); v } else { let x = '+fe('a')+'; let y = '+fe('b','d2')+'; '+FD+'u8(0) } ','d2')
    g('良',w+' 前に使ってから渡す',f,'let u = '+rd('p2')+'; let v = pk(a, b, d1, p); finalize_domain(d2); u ')
S2='d: LifetimeDomain, x: LifetimeDomain'
g('悪','腕ごとに別のDomainで終える',pk(END1('b','d')+RB,END1('a','x')+'b',DONE+'; finalize_domain(x); u8(1)',S2).replace('finalize_domain(d); v;','finalize_domain(d); '),'pk(a, b, d1, d2, p) ','d1','d2')
g('悪','選んだ後に別のDomainで使う',pk(END1('b','d')+RB,END1('a','d')+'b','finalize_domain(d); '+DONE.replace('loan_read(d)','loan_read(x)').replace('read(d)','read(x)').replace('finalize_domain(d)','finalize_domain(x)'),S2),'pk(a, b, d1, d2, p) ')
g('良','無関係のDomainも受け取る（後の仮引数）',pk(END1('b','d')+RB,END1('a','d')+'b','finalize_domain(x); '+DONE,S2),'pk(a, b, d1, d2, p) ')
g('良','無関係のDomainも受け取る（先の仮引数）',pk(END1('b','d')+RB,END1('a','d')+'b','finalize_domain(x); '+DONE,'x: LifetimeDomain, d: LifetimeDomain'),'pk(a, b, d2, d1, p) ')
g('悪','無関係のDomainと取り違えて呼ぶ',pk(END1('b','d')+RB,END1('a','d')+'b','finalize_domain(x); '+DONE,S2),'pk(a, b, d2, d1, p) ')
g('良','腕の中で作り直す',pk(END1('b','d')+NEWE.replace('d1','d'),END1('a','d')+'b'),'let v = pk(a, b, d1, p); finalize_domain(d2); v ')
g('悪','作り直し、前のptrで読む',pk(END1('b','d')+NEWE.replace('d1','d'),END1('a','d')+'b').replace('{ let k','{ let old = a@at; let k').replace(rd('at','d'),rd('old','d')),'let v = pk(a, b, d1, p); finalize_domain(d2); v ')
LOOP='fn pk(a: E, b: E, d: LifetimeDomain, p: bool) -> u8 { let k = loop (x = a, y = b, i = u8(0)) { if (i < u8(3)) { continue(y, x, i + u8(1)); } else { '+END1('y','d')+'break x; } }; '+DONE+' }\n'
g('良','関数の中のくり返し',LOOP,'let v = pk(a, b, d1, p); finalize_domain(d2); v ')
g('悪','関数の中のくり返し、別のDomain',LOOP,'let v = pk(a, b, d1, p); finalize_domain(d2); v ','d2')
g('悪','関数の中のくり返し、両方とも渡さないDomain',LOOP,'let v = pk(a, b, d1, p); finalize_domain(d2); v ','d2','d2')
g('悪','終えた包みを渡す',SW,'let E { at: o1, mem: o2 } = a; let o3 = loan_exclusive_read(d1) { |z| destroy(o1, z) }; let o4 = loan_read(d1) { |s| initialize(o3, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; let v = pk(E { at: o1, mem: o2 }, b, d1, p); finalize_domain(d2); v ')
g('悪','部品を混ぜて渡す',SW,'let E { at: o1, mem: o2 } = a; let E { at: o3, mem: o4 } = b; let v = pk(E { at: o1, mem: o4 }, E { at: o3, mem: o2 }, d1, p); finalize_domain(d2); v ')
ST='struct G { at: ptr<Node>, mem: Allocation, life: LifetimeDomain }\n'
# 渡すDomainが根を治めない関数。根は1つで、関数は触らない
ID=ST+'fn pk(a: E, d: LifetimeDomain, p: bool) -> G { let k = if (p) { '+RB+' } else { a }; let E { at, mem } = k; G { at: at, mem: mem, life: d } }\n'
G1='let yy = '+fe('b')+'; let G { at, mem, life } = pk(a, d2, p); let v = '+rd('at','%s')+'; let e = loan_exclusive_read(%s) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); finalize_domain(d1); finalize_domain(life); v '
g('良','治めないDomainと一緒に返し、正しいDomainで使う',ID,G1%('d1','d1'))
g('悪','治めないDomainと一緒に返し、そのDomainで使う',ID,G1%('life','life'))
G2='let G { at, mem, life } = pk(a, b, d1, p); let v = '+rd('at','life')+'; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); finalize_domain(life); finalize_domain(d2); v '
GV=ST+'fn pk(a: E, b: E, d: LifetimeDomain, p: bool) -> G { let k = if (p) { '+END1('b','d')+RB+' } else { '+END1('a','d')+'b }; let E { at, mem } = k; G { at: at, mem: mem, life: d } }\n'
g('良','選んで、Domainと一緒に返す',GV,G2)
g('悪','選んで返す、aだけ別のDomain',GV,G2,'d1','d2')
g('悪','選んで返す、bだけ別のDomain',GV,G2,'d2')
g('悪','選んで返し、元のaを使う',GV,G2.replace('finalize_domain(d2); v','finalize_domain(d2); let w = '+fe('a')+'; v'))
g('悪','選んで返し、関数の前のptrで読む',GV,G2.replace(rd('at','life'),rd('p1','life')))
ON=ST+'fn pk(a: E, b: E, d: LifetimeDomain, p: bool) -> G { let k = if (p) { '+END1('b','d')+'a } else { '+END1('b','d')+RB+' }; let E { at, mem } = k; G { at: at, mem: mem, life: d } }\n'
g('良','bだけ終え、aは触らずに返す',ON,G2)
g('悪','bだけ終え、aは触らずに返す、aが別のDomain',ON,G2,'d1','d2')
G3='let yy2 = u8(0); let G { at, mem, life } = pk(a, b, d1, p); let v = '+rd('at','d2')+'; let e = loan_exclusive_read(d2) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); finalize_domain(life); finalize_domain(d2); v '
g('測','bだけ終え、aは別のDomainのまま正しく使う',ON,G3,'d1','d2')
