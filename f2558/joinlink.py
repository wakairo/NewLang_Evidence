# 腕ごとに違うつなぎ方をしてから直和などを返す関数（#2555）。返った後に節qを終わらせ、pのつなぎをたどる。
#   python3 joinlink.py [-v] コンパイラの元 newlangc…     答え：どの腕でも、pがqを指したまま残らなければ ok
import sys,os,itertools,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../f2548')); a=[x for x in sys.argv[1:] if x[0]!='-']; sys.path.insert(0,a[0]+'/tests/p2475')
from limitsrc import run
from concurrent.futures import ThreadPoolExecutor
import limits as l
O='Option<ptr<Node>>'; S=f'on: bool, p: ptr<Node>, q: ptr<Node>, n: usize, stable: ref<read,LifetimeDomain>'
WR={'-':'','q':f'link(p, {O}::Some(q), stable);','0':f'link(p, {O}::None, stable);','p':f'link(p, {O}::Some(p), stable);'}
RET={'u8':('u8','u8(1)','u8(2)'),'option':('Option<u8>','Option<u8>::Some(u8(1))','Option<u8>::None'),'ptr':(O,f'{O}::Some(p)',f'{O}::None'),'sum':('Got','Got::Hit(u8(1))','Got::Miss'),'wrapped':('Found',f'Found::At({O}::Some(p))','Found::No')}
FORM={'value':'if (on) {{ {a} {x} }} else {{ {b} {y} }}','return':'if (on) {{ {a} return {x}; }} else {{ {b} return {y}; }}','loop':'loop (i = usize(0)) {{ if (i < n) {{ if (on) {{ {a} return {x}; }} else {{ unit }}; continue(i + usize(1)); }} else {{ {b} return {y}; }} }}',
'let':'let r = if (on) {{ {a} {x} }} else {{ {b} {y} }}; r','match':'let k = if (on) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; match k {{ Some(z) => {{ {a} {x} }}, None => {{ {b} {y} }}, }}'}
V='let t = loan_read(life) { |stable| find(pick, p0, p1, usize(3), stable) };\n'
W='let t9 = loan_read(life) { |stable| next(p0, stable) };\nmatch t9 { None => { unit }, Some(node) => { let k = loan_read(life) { |stable| key(node, stable) }; unit }, };\n'
J={}
for ini,x,y,(f,b),(r,(ty,rx,ry)) in itertools.product('0q','-q0p','-q0p',FORM.items(),RET.items()):
    end=[ini if w=='-' else w for w in(x,y)]; g='bad' if 'q' in end else 'ok'
    pre=(f'let set = loan_read(life) {{ |stable| link(p0, {O}::Some(p1), stable) }};\n' if ini=='q' else '')+V
    J[f'{ini}/{x}{y}/{f}/{r}/{g}']=l.program(2,f'sum Got {{ Hit(u8), Miss }}\nsum Found {{ At({O}), No }}\nfn find({S}) -> {ty} {{ {b.format(a=WR[x],b=WR[y],x=rx,y=ry)} }}\n',pre,W,1)
for k in a[1:]:
    c=collections.Counter(); w=collections.Counter()
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda t:run(k,t),J.values()))
    for n,r in zip(J,R):
        g=n.split('/')[-1]; ok=r[:2]=='OK'; c[g,'受理' if ok else '拒否']+=1; ok or w.update([(g,n.split('/')[2],r)])
        if '-v' in sys.argv or g=='bad' and ok: print('!!!' if g=='bad' and ok else '   ',n,r)
    print(k,len(J),dict(c)); [print('  ',*x,y) for x,y in w.most_common(14)]
