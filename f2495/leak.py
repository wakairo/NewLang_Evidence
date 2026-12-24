# REL=1 では、値の範囲には現れない「x <= m」の関係を使う。
# まとめる呼出しは漏れの後に置く（先の道から順に試すので、前に置くと、上限に届く前に別の道で止まる）。
# 1本にまとめた呼出しの中の、片方の道だけの確認や値の由来が、戻った後へ漏れないか。ok=両方の道で本当、bad=片方だけ。
import pth; from pth import *
L="link(a, Option<ptr<Node>>::Some(b), s)"; K="link(a, Option<ptr<Node>>::None, s)"
# choose はどちらのノードへつなぐかが道で変わるので、先に読むだけで道ごとの検査になる。6回で上限を超える
Wn='loan_read(life) { |s| choose(pick, a, c, b, s) };\n'*6+'{ '+RD+'unit };\n{ '+RC+'unit };\n'
W1=Wn.split('\n')[0]+'\n{ '+RD+'unit };\n{ '+RC+'unit };\n'
TAIL=T2.replace(EN,end('c')+EN)
pick=lambda y,n:f"if (pick) {{ {L}; {y} }} else {{ {n} }}"
RDX=lambda n:f"let ar = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}}; let g = loan_read(ar) {{ |r| read(element(array_span(r), {n})) }};\n"
F2=FN+"""fn exb(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, mx: usize, s: ref<read,LifetimeDomain>) -> bool { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return true; } else { unit }; j < usize(4) }
fn exbn(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, mx: usize, s: ref<read,LifetimeDomain>) -> bool { let r = exb(on, p, q, j, mx, s); link(p, Option<ptr<Node>>::None, s); r }
fn exq(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, mx: usize, s: ref<read,LifetimeDomain>) -> Option<u8> { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return Option<u8>::Some(u8(1)); } else { unit }; if (j < usize(4)) { Option<u8>::Some(u8(1)) } else { Option<u8>::None } }
fn exqn(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, mx: usize, s: ref<read,LifetimeDomain>) -> Option<u8> { let r = exq(on, p, q, j, mx, s); link(p, Option<ptr<Node>>::None, s); r }
fn exf(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, mx: usize, s: ref<read,LifetimeDomain>) -> unit { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return unit; } else { unit }; assert(j < usize(4)); unit }
fn exe(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, mx: usize, s: ref<read,LifetimeDomain>) -> unit { exf(on, p, q, j, mx, s); link(p, Option<ptr<Node>>::None, s) }
fn exr(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return j; } else { unit }; k }
fn exr2(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return j; } else { return k; } }
fn exro(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> Option<usize> { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return Option<usize>::Some(j); } else { unit }; Option<usize>::Some(k) }
fn exn(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { let r = exr(on, p, q, j, k, s); link(p, Option<ptr<Node>>::None, s); r }
fn exn2(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { let r = exr2(on, p, q, j, k, s); link(p, Option<ptr<Node>>::None, s); r }
fn exno(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> Option<usize> { let r = exro(on, p, q, j, k, s); link(p, Option<ptr<Node>>::None, s); r }
fn opb(on: bool) -> Option<u8> { if (on) { Option<u8>::Some(u8(1)) } else { Option<u8>::None } }
fn mat(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { let r = match opb(on) { None => { k }, Some(t) => { link(p, Option<ptr<Node>>::Some(q), s); j }, }; link(p, Option<ptr<Node>>::None, s); r }
fn matn(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { let r = match opb(on) { None => { link(p, Option<ptr<Node>>::Some(q), s); j }, Some(t) => { k }, }; link(p, Option<ptr<Node>>::None, s); r }
fn exc(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, mx: usize, s: ref<read,LifetimeDomain>) -> unit { if (on) { link(p, Option<ptr<Node>>::Some(q), s); assert(j < usize(4)); return unit; } else { unit }; unit }
fn excn(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, mx: usize, s: ref<read,LifetimeDomain>) -> unit { exc(on, p, q, j, mx, s); link(p, Option<ptr<Node>>::None, s) }
fn idu(x: usize) -> usize { x }
fn uu(x: unit) -> unit { x }
struct P2 { m: usize, n: usize }
fn sel(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> usize { let r = if (on) { link(p, Option<ptr<Node>>::Some(q), s); j } else { k }; link(p, Option<ptr<Node>>::None, s); r }
fn selo(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> Option<usize> { let r = if (on) { link(p, Option<ptr<Node>>::Some(q), s); j } else { k }; link(p, Option<ptr<Node>>::None, s); Option<usize>::Some(r) }
fn selp(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, s: ref<read,LifetimeDomain>) -> P2 { let r = if (on) { link(p, Option<ptr<Node>>::Some(q), s); j } else { k }; link(p, Option<ptr<Node>>::None, s); P2 { m: r, n: r } }
fn setw(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, k: usize, w: ref<write,usize>, s: ref<read,LifetimeDomain>) -> unit { if (on) { link(p, Option<ptr<Node>>::Some(q), s); let o = replace(w, j); unit } else { let o = replace(w, k); unit }; link(p, Option<ptr<Node>>::None, s) }
fn chk(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, s: ref<read,LifetimeDomain>) -> unit { if (on) { link(p, Option<ptr<Node>>::Some(q), s); assert(j < usize(4)); unit } else { unit }; link(p, Option<ptr<Node>>::None, s) }
fn ret1(on: bool, p: ptr<Node>, q: ptr<Node>, j: usize, s: ref<read,LifetimeDomain>) -> bool { if (on) { link(p, Option<ptr<Node>>::Some(q), s); link(p, Option<ptr<Node>>::None, s); return j < usize(4); } else { unit }; true }
"""
if os.environ.get('REL'):
    RDX=lambda n:f"let dx = mx - {n};\n"
def two(shape): return {'ok':shape(3,2),'bad':shape(3,99)}
S={}
# j,k は動く値にする
def V(j,k):
    if k==2: return f"let j = idu(usize({j})); let k = idu(usize({k})); let z = if (pick) {{ j }} else {{ k }};\n"
    return "let c1 = chance(); let c2 = chance(); let j = if (c1) { usize(3) } else { usize(99) }; let k = if (c2) { usize(3) } else { usize(99) }; let z = if (pick) { j } else { k };\n"
A4='assert(j < usize(4));\n'; AK='assert(k < usize(4));\n'
J=lambda y,n:f"let r = {pick(y,n)}; {K}; r"
U=lambda y:f"{pick(y+' unit','unit')}; {K}"
SH={
 'exsb': lambda: "let t = loan_read(life) { |s| exbn(pick, a, b, z, mx, s) };\nassert(t);\n"+RDX('z'),
 'exsq': lambda: "let t = loan_read(life) { |s| exqn(pick, a, b, z, mx, s) };\nmatch t { None => { unit }, Some(u) => { "+RDX('z').replace("let dx","let dy")+"unit }, };\n",
 'exs': lambda: A4+"let n = loan_read(life) { |s| exn(pick, a, b, k, j, s) };\n"+RDX('n'),
 'exs2': lambda: A4+"let n = loan_read(life) { |s| exn2(pick, a, b, k, j, s) };\n"+RDX('n'),
 'exso': lambda: A4+"let o = loan_read(life) { |s| exno(pick, a, b, k, j, s) };\nlet n = match o { None => { usize(0) }, Some(t) => { t }, };\n"+RDX('n'),
 'exsl': lambda: "let n = loan_read(life) { |s| exn(pick, a, b, k, j, s) };\n"+A4+RDX('n'),
 'exsi': lambda: A4+"let n = loan_read(life) { |s| let r = exr(pick, a, b, k, j, s); link(a, Option<ptr<Node>>::None, s); r };\n"+RDX('n'),
 'exsa': lambda: A4+"let n = loan_read(life) { |s| idu({ let r = exr(pick, a, b, k, j, s); link(a, Option<ptr<Node>>::None, s); r }) };\n"+RDX('n'),
 'exse': lambda: "loan_read(life) { |s| exe(pick, a, b, z, mx, s) };\n"+RDX('z'),
 'exsf': lambda: "loan_read(life) { |s| exf(pick, a, b, z, mx, s); link(a, Option<ptr<Node>>::None, s) };\n"+RDX('z'),
 'exsw': lambda: A4+"let x = usize(0);\nloan_read(life) { |s| let r = exr(pick, a, b, k, j, s); link(a, Option<ptr<Node>>::None, s); loan_write(x) { |w| let o = replace(w, r); unit } };\n"+RDX('x'),
 'exn': lambda: A4+"let n = loan_read(life) { |s| exn(pick, a, b, j, k, s) };\n"+RDX('n'),
 'exn2': lambda: A4+"let n = loan_read(life) { |s| exn2(pick, a, b, j, k, s) };\n"+RDX('n'),
 'mat': lambda: A4+"let n = loan_read(life) { |s| mat(pick, a, b, j, k, s) };\n"+RDX('n'),
 'matn': lambda: A4+"let n = loan_read(life) { |s| matn(pick, a, b, j, k, s) };\n"+RDX('n'),
 'exno': lambda: A4+"let o = loan_read(life) { |s| exno(pick, a, b, j, k, s) };\nlet n = match o { None => { usize(0) }, Some(t) => { t }, };\n"+RDX('n'),
 'excn': lambda: "loan_read(life) { |s| excn(pick, a, b, z, mx, s) };\n"+RDX('z'),

 'arg-assert':  lambda: f"loan_read(life) {{ |s| uu({{ {U('assert(z < usize(4));')} }}) }};\n"+RDX('z'),
 'loan-assert': lambda: f"loan_read(life) {{ |s| {U('assert(z < usize(4));')} }};\n"+RDX('z'),
 'callee-assert': lambda: "loan_read(life) { |s| chk(pick, a, b, z, s) };\n"+RDX('z'),
 'arg-value':   lambda: A4+f"let n = loan_read(life) {{ |s| idu({{ {J('j','k')} }}) }};\n"+RDX('n'),
 'loan-value':  lambda: A4+f"let n = loan_read(life) {{ |s| {J('j','k')} }};\n"+RDX('n'),
 'callee-value':lambda: A4+"let n = loan_read(life) { |s| sel(pick, a, b, j, k, s) };\n"+RDX('n'),
 'value-later': lambda: "let n = loan_read(life) { |s| sel(pick, a, b, j, k, s) };\n"+A4+RDX('n'),
 'loan-later':  lambda: f"let n = loan_read(life) {{ |s| {J('j','k')} }};\n"+A4+RDX('n'),
 'callee-some': lambda: A4+"let o = loan_read(life) { |s| selo(pick, a, b, j, k, s) };\nlet n = match o { None => { usize(0) }, Some(t) => { t }, };\n"+RDX('n'),
 'callee-field':lambda: A4+"let o = loan_read(life) { |s| selp(pick, a, b, j, k, s) };\nlet n = o@n;\n"+RDX('n'),
 'write-place': lambda: A4+"let x = usize(0);\nloan_read(life) { |s| loan_write(x) { |w| setw(pick, a, b, j, k, w, s) } };\n"+RDX('x'),
 'loan-place':  lambda: A4+f"let x = usize(0);\nloan_read(life) {{ |s| {pick('loan_write(x) { |w| let o = replace(w, j); unit }','loan_write(x) { |w| let o = replace(w, k); unit }')}; {K} }};\n"+RDX('x'),
 'arg-place':   lambda: A4+f"let x = usize(0);\nloan_read(life) {{ |s| uu({{ {pick('loan_write(x) { |w| let o = replace(w, j); unit }','loan_write(x) { |w| let o = replace(w, k); unit }')}; {K} }}) }};\n"+RDX('x'),
 'return-test': lambda: "let t = loan_read(life) { |s| ret1(pick, a, b, z, s) };\nassert(t);\n"+RDX('z'),
}
def rel(t):
    if not os.environ.get('REL'): return t
    t=t.replace('j < usize(4)','j <= mx').replace('z < usize(4)','z <= mx').replace('k < usize(4)','k <= mx')
    t=re.sub(r'(fn (?:chk|ret1)\([^)]*?j: usize,)',r'\1 mx: usize,',t)
    t=t.replace('b, z, s)','b, z, mx, s)')
    M="let c3 = chance(); let mx = if (c3) { usize(3) } else { usize(99) };\n"
    t=t.replace('let j = idu(usize(3)); let k = idu(usize(2));',"let c1 = chance(); let j = if (c1) { usize(3) } else { usize(99) }; let k = j;")
    return t.replace("let z = if",M+"let z = if") if 'let c1' in t else t
def cases():
    D={}
    for n,f in SH.items():
        for t,(j,k) in {'ok':(3,2),'bad':(3,99)}.items():
            for w,ws in (('m',Wn),('1',W1)):
                D[f'{n}/{t}/{w}']=prog(F2,V(j,k)+f()+ws+TAIL,'abc')
        # 対照：両方の値を確かめれば通ってよい
        D[f'{n}/both/m']=prog(F2,V(3,99)+'assert(z < usize(4));\n'+AK+f()+Wn+TAIL,'abc')
    return {k:rel(v) for k,v in D.items()}
if __name__=='__main__':
    D={k:v for k,v in cases().items() if re.search(os.environ.get('ONLY','.'),k)}
    go(D,limit=int(os.environ.get('LIM','0')))
