# 呼ぶ側のOption・structを関数が書き換える形。違う中身を「同じ」と言わないか。壊れは、最初の道では起きない側に置く。
import sys; import leak; from leak import *
S="on: bool, p: ptr<Node>, q: ptr<Node>, w: ref<write,Option<usize>>, s: ref<read,LifetimeDomain>"
S2=S.replace('Option<usize>','Option<ptr<Node>>')
C="link(p, Option<ptr<Node>>::None, s)"; L="link(p, Option<ptr<Node>>::Some(q), s)"
SO=lambda n:f"store(w, Option<usize>::Some(usize({n})));"; NO="store(w, Option<usize>::None);"
def fn(n,a,b,s=S): return f"fn {n}({s}) -> unit {{ if (on) {{ {L}; {a} unit }} else {{ {b} unit }}; {C} }}\n"
PS=lambda x:f"store(w, Option<ptr<Node>>::Some({x}));"
FS=FN+fn('ss',SO(2),SO(2))+fn('sd',SO(2),SO(9))+fn('sn',SO(2),NO)+fn('ns',NO,SO(9))+fn('nn',NO,NO)+fn('one',SO(2),'')+fn('pp',PS('q'),PS('q'),S2)+fn('pq',PS('p'),PS('q'),S2)+fn('pn',"store(w, Option<ptr<Node>>::None);",PS('q'),S2)
X="let x = Option<usize>::Some(usize(1));\n"; Y="let y = Option<ptr<Node>>::Some(b);\n"
cal=lambda f,x='x':f"loan_read(life) {{ |s| loan_write({x}) {{ |w| {f}(pick, a, b, w, s) }} }};\n"
IDX2="let ar = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}; let g = loan_read(ar) { |r| read(element(array_span(r), t)) }; unit"
BADI=IDX2.replace(', t)',', usize(9))')
use=lambda none,some:f"match x {{ None => {{ {none} }}, Some(t) => {{ {some} }}, }};\n"
FY="match y { None => { unit }, Some(t) => { let g = loan_read(life) { |s| key(t, s) }; unit }, };\n"
D={'ss/ok':X+cal('ss')*3+use('unit',IDX2),'sd/bad':X+cal('sd')*3+use('unit',IDX2),'sn/ok':X+cal('sn')+use('unit',IDX2),'sn/bad':X+cal('sn')*3+use(BADI,'unit'),
'ns/bad':X+cal('ns')*3+use('unit',IDX2),'nn/ok':X+cal('nn')*3+use('unit',BADI),'nn/bad':X+cal('nn')*3+use(BADI,'unit'),'one/ok':X+cal('one')*3+use('unit',IDX2),'one/bad':X.replace('usize(1)','usize(9)')+cal('one')*3+use('unit',IDX2)}
END0=end('b')+'{ '+RD+'unit };\n{ '+RC+'unit };\n'+FY0+end('a')+end('c')+EN if False else None
def cases():
    o={k:prog(FS,v+Wn+TAIL,'abc') for k,v in D.items()}
    pre=lambda f:Y+cal(f,'y')*3+Wn
    o['pp/ok']=prog(FS,pre('pp')+FY+TAIL,'abc')
    for f in('pp','pq','pn'): o[f'{f}-stale/bad']=prog(FS,pre(f)+end('b')+FY+end('a')+end('c')+EN,'abc')
    o['nn2-stale/ok']=prog(FS.replace(fn('pn',"store(w, Option<ptr<Node>>::None);",PS('q'),S2),fn('pn',"store(w, Option<ptr<Node>>::None);","store(w, Option<ptr<Node>>::None);",S2)),pre('pn')+end('b')+FY+end('a')+end('c')+EN,'abc')
    return o
if __name__=='__main__':
    d='/tmp/w/r/'; 
    for n,s in cases().items():
        open(d+'o.nl','w').write(s); out=[]
        for c in sys.argv[1:]:
            r=run([f'/tmp/{c}/newlangc','--check',d+'o.nl'],timeout=20); out.append('OK' if not r.returncode else (re.search(r'\[([\w-]+)\]',r.stderr) or [0,r.stderr[-90:]])[1])
        print(n,*out,sep=' | ',flush=True)
