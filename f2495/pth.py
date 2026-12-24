# 呼出しの後で経路をまとめてよいか、の対。候補を見る前に固定。REP=同じ呼出しの回数。
import sys; from lib import *
exec(open('t1.py').read().split("C={}")[0].split('import *')[1])
FOL="let m = loan_read(life) { |s| next(%s, s) };\nlet v = match m { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };\n"
SG="on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>"
LK=lambda x,y:f"link({x}, Option<ptr<Node>>::Some({y}), s)"
CT=lambda x:f"link({x}, Option<ptr<Node>>::None, s)"
FN=f"""fn whole({SG}) -> unit {{ if (on) {{ {LK('p','q')}; unit }} else {{ unit }}; {CT('p')}; unit }}
fn choose(on: bool, p: ptr<Node>, c: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {{ let w = if (on) {{ p }} else {{ c }}; {LK('w','q')}; {CT('w')}; unit }}
fn chooseleak(on: bool, p: ptr<Node>, c: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {{ let w = if (on) {{ p }} else {{ c }}; {LK('w','q')}; {CT('p')}; unit }}
fn half({SG}) -> unit {{ if (on) {{ {LK('p','q')}; unit }} else {{ {CT('p')}; unit }}; unit }}
fn tell({SG}) -> bool {{ if (on) {{ {LK('p','q')}; true }} else {{ {CT('p')}; false }} }}
fn cutif({SG}) -> unit {{ if (on) {{ {CT('p')}; unit }} else {{ unit }}; unit }}
fn cutnot({SG}) -> unit {{ if (on) {{ unit }} else {{ {CT('p')}; unit }}; unit }}
fn give({SG}) -> Option<ptr<Node>> {{ if (on) {{ Option<ptr<Node>>::Some(q) }} else {{ Option<ptr<Node>>::None }} }}
fn pickp({SG}) -> ptr<Node> {{ if (on) {{ p }} else {{ q }} }}
fn small(on: bool, n: usize) -> usize {{ if (on) {{ if (n < usize(4)) {{ n }} else {{ usize(0) }} }} else {{ n }} }}
fn small2(on: bool, n: usize) -> usize {{ if (on) {{ if (n < usize(4)) {{ n }} else {{ usize(0) }} }} else {{ usize(1) }} }}
"""
call=lambda f,on='pick':f"loan_read(life) {{ |s| {f}({on}, a, b, s) }}"
EN="finalize_domain(life)\n"; RD=FOL%'a'+"assert(v == u32(0));\n"; TAIL=end('b')+RD+end('a')+EN
REP=int(os.environ.get('REP','1')); W=(call('whole')+';\n')*REP
IDX=lambda f:f"let n = {f}(pick, usize(%s)); let ar = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}}; let g = loan_read(ar) {{ |r| read(element(array_span(r), n)) }};\n"
W2='loan_read(life) { |s| choose(pick, a, c, b, s) };\n'*REP; RC=FOL%'c'+'assert(v == u32(0));\n'
T2=end('b')+'{ '+RD+'unit };\n'+'{ '+RC+'unit };\n'+end('a')+EN
C={
'caller-choose/ok':W2+T2,
'caller-choose/bad':W2+'loan_read(life) { |s| chooseleak(pick, a, c, b, s) };\n'+T2,
'caller-choose-first/bad':'loan_read(life) { |s| chooseleak(pick, a, c, b, s) };\n'+W2+T2,
'undone/ok':W+TAIL,
'undone-then-half/bad':W+call('half')+';\n'+TAIL,
'half-then-undone/ok':call('half')+';\n'+W+TAIL,
'half-mid/bad':W+call('half')+';\n'+(call('give')+';\n')*REP+TAIL,
'result-link/ok':W+f"let f = {call('tell')};\nif (f) {{ {call('cutif','true')} }} else {{ unit }};\n"+TAIL,
'result-link/bad':W+f"let f = {call('tell')};\nif (f) {{ unit }} else {{ {call('cutif','true')} }};\n"+TAIL,
'caller-choice/ok':call('half')+';\n'+W.replace('whole(pick, a, b','whole(pick, c, b')+call('cutif')+';\n'+TAIL,
'caller-choice/bad':call('half')+';\n'+W.replace('whole(pick, a, b','whole(pick, c, b')+call('cutnot')+';\n'+TAIL,
'which-pointer/ok':W+f"let w = {call('pickp')};\n"+"let k = loan_read(life) { |s| key(w, s) };\n"+TAIL,
'which-pointer/bad':W+f"let w = {call('pickp')};\n"+end('b')+"let k = loan_read(life) { |s| key(w, s) };\n"+end('a')+EN,
'kept-option/ok':W+f"let w = {call('give')};\nlet k = match w {{ None => {{ u32(0) }}, Some(t) => {{ loan_read(life) {{ |s| key(t, s) }} }}, }};\n"+TAIL,
'kept-option/bad':W+f"let w = {call('give')};\n"+end('b')+"let k = match w { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };\n"+end('a')+EN,
'fact/ok':W+IDX('small2')%3+TAIL,
'fact/bad':W+IDX('small')%99+TAIL,
}
def cases():
    D={}
    for n,b in C.items():
        if n.startswith('caller'): b=b.replace(EN,end('c')+EN)
        D[n]=prog(FN,b,'abc' if n.startswith('caller') else 'ab')
    return D
if __name__=='__main__': go(cases())
