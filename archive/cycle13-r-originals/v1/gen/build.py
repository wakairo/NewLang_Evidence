import json,os,re,hashlib,sys
from lib import *
import groups_a,groups_b,groups_c
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','orig'); os.makedirs(R,exist_ok=True)
M=[]
JUNK=d('''
struct Unrelated { flag: bool, width: u16 }

sum UnrelatedState { Idle, Busy(u8), }

fn unrelated_twice(x: u16) -> m16 {
    m16(x) + m16(x)
}

fn unrelated_level(s: UnrelatedState) -> u8 {
    match s {
        Idle => { u8(0) },
        Busy(n) => { n },
    }
}

fn unrelated_width(u: Unrelated) -> u16 {
    if (u@flag) { u@width } else { u16(0) }
}
''')
def put(fid,src,**k):
    line=None
    if '@@' in src:
        assert src.count('@@')==1,fid
        line=src[:src.index('@@')].count('\n')+1; src=src.replace('@@','')
    assert 'CALL' not in src,fid
    for o,c in ('{}','()','[]'): assert src.count(o)==src.count(c),(fid,o)
    assert '\t' not in src
    open(f'{R}/{fid}.nl','w').write(src)
    e=dict(id=fid,file=f'{fid}.nl',line=line,**k)
    assert (e['expect']=='reject')==(line is not None),fid
    M.append(e)
for n,x in enumerate(groups_a.G):
    N=x['name'];D=x['d'];I=x['id'];raw=x.get('rawmain');mk=x.get('mark')
    prog=lambda body,call:(body if raw else main(body)).replace('CALL',call)
    ren=lambda s:re.sub(rf'\b{N}\b',x['new'],s)
    j=(lambda s:JUNK+s) if n%2==0 else (lambda s:s+JUNK)
    P=lambda f,form,src,**k:put(f'{I}-{f}',src,group=I,form=form,expect='accept',mark=mk,**k)
    P('d','definition',D,run='check')
    P('dj','definition+unrelated',j(D),run='check')
    P('ds','definition+relay',D+x['relay'],run='check')
    P('s','small direct',D+prog(x['small'],N),run='main')
    P('t','typical direct',D+prog(x['typ'],N),run='main')
    P('rs','small relayed',D+x['relay']+prog(x['small'],'relay_call'),run='main')
    P('rt','typical relayed',D+x['relay']+prog(x['typ'],'relay_call'),run='main')
    P('n','typical renamed',ren(D+prog(x['typ'],N)),run='main')
    P('u','typical+unrelated',j(D+prog(x['typ'],N)),run='main')
    if x['export']:
        P('x','export(c)',x['export'],run='lib',driver=x['drv'])
        P('xm','export(c)+main',x['export']+prog(x['typ'],N),run='main')
    q=x['neg']
    put(f'{I}-v',q['src'],group=I,form='violation:'+q['kind'],expect='reject',section=q['sec'],reason=q['why'],mark=mk,run='check')
for x in groups_b.B:
    put(x['id'],x['src']+x['main'],group=x['id'],form='B',expect='accept',contract=x['contract'],mark=x['mark'],run='main')
for x in groups_c.C:
    put(x['id']+'-ok',x['good'],group=x['id'],form='C fixed',expect='accept',mark=x['mark'],run='main')
    put(x['id']+'-ng',x['bad'],group=x['id'],form='C wrong',expect='reject',section=x['sec'],reason=x['why'],mark=x['mark'],run='check')
    put(x['id']+'-nd',x['bad'][:x['bad'].index('fn main()')],group=x['id'],form='C wrong, definition only',expect='reject',section=x['sec'],reason=x['why'],mark=x['mark'],run='check')
K="fn pass(x: u8) -> u8 {\n    x\n}\n\nfn main() -> unit {\n    let r = pass(u8(3));\n    assert(r == u8(%d));\n    unit\n}\n"
put('K1',K%3,group='K',form='calibration: assert true',expect='accept',run='main')
put('K2',K%4,group='K',form='calibration: assert false must trap at run time (or be refused)',expect='accept',run='trap')
json.dump(M,open(f'{R}/manifest.json','w'),ensure_ascii=False,indent=1)
from collections import Counter
print(len(M),Counter((e['id'][0],e['expect']) for e in M),'marked',sum(1 for g in {(e['group']) for e in M if e.get('mark')}))
