# a call with a link choice inside that also computes, called REP times; the numbers must not come from one path
import pth; from pth import *
def F(a,b,pre='',post=''):
    return FN+f"""fn mix(on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>, x: usize, y: usize) -> usize {{ assert(x <= usize(100)); assert(y <= usize(100)); {pre} let r = if (on) {{ {LK('p','q')}; {a} }} else {{ {b} }}; {CT('p')}; {post} r }}
fn boxed(on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>, x: usize, c: ref<write,usize>) -> unit {{ assert(x <= usize(100)); if (on) {{ {LK('p','q')}; store(c, {a.replace('y','usize(1)')}); unit }} else {{ store(c, {b.replace('y','usize(1)')}); unit }}; {CT('p')}; unit }}
fn ask(on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>, x: usize) -> bool {{ let r = if (on) {{ {LK('p','q')}; x < usize(4) }} else {{ x < usize(9) }}; {CT('p')}; r }}
"""
T3=T2.replace(EN,end('c')+EN)
def use(cond,idx='n',x=2,y=1):
    return f"""fn go(pick: bool, a: ptr<Node>, b: ptr<Node>, s: ref<read,LifetimeDomain>, x: usize, y: usize) -> u8 {{ BODY }}""".replace('BODY',"WS "+f"let n = mix(pick, a, b, s, x, y); let ar = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}}; if ({cond}) {{ loan_read(ar) {{ |r| read(element(array_span(r), {idx})) }} }} else {{ u8(0) }}")
WS=lambda n:"mix(pick, a, b, s, x, y); "*n
run=lambda x,y:f"loan_read(life) {{ |s| go(pick, a, b, s, usize({x}), usize({y})) }};\n"
D={}
for R in (0,5):
    def add(n,fn,cond,idx,x,y): D[f'{n}/{R}']=prog(fn+use(cond,idx).replace('WS ',WS(R))+"\n",W2+run(x,y)+T3,'abc')
    add('checked/ok',F('x + y','x'),'n < usize(4)','n',2,1)
    add('checked/bad',F('x + y','x'),'n <= usize(4)','n',3,1)
    # only the first path says that n is at least x
    add('below/bad',F('x + y','y'),'n < usize(4)','x',50,1)
    add('below2/bad',F('x','x + y'),'n < usize(4)','y',1,50)
    add('below-both/ok',F('x + y','y + x'),'n < usize(4)','x',2,1)
    add('one-assert/bad',F('{ assert(x < usize(4)); y }','y'),'true','x',9,1)
    add('both-assert/ok',F('{ assert(x < usize(4)); y }','{ assert(x < usize(4)); y }'),'true','x',2,1)
    g=use('true','x').replace('WS ',WS(R)).replace('let n = mix(pick, a, b, s, x, y);','let k = ask(pick, a, b, s, x);').replace('if (true)','if (k)')
    D[f'ask/bad/{R}']=prog(F('x','y')+g+"\n",W2+run(7,1)+T3,'abc')
    D[f'ask/ok/{R}']=prog(F('x','y').replace('usize(9)','usize(3)')+g+"\n",W2+run(2,1)+T3,'abc')
    g=use('n < usize(4)','x').replace('WS ',WS(R)).replace('let n = mix(pick, a, b, s, x, y);','let c = usize(0); loan_write(c) { |w| boxed(pick, a, b, s, x, w) }; let n = c;')
    D[f'boxed/bad/{R}']=prog(F('x','y')+g+"\n",W2+run(50,1)+T3,'abc')
if __name__=='__main__': go(D)
