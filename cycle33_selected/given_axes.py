"""PR 2669: both arms of a match hand back one value from before. Value x match x use x place. python3 given_axes.py newlangc... : where --check and the C differ."""
import sys,re,collections,itertools,run
from concurrent.futures import ThreadPoolExecutor
import giveback69 as g
H=g.H+'''sum Box { Gone(u8), Kept(Claim), Lost }
fn bclose(b: Box) -> u8 { match b { Gone(v) => { v }, Kept(z) => { shut(z) }, Lost => { u8(0) }, } }
fn make(c: bool, a: Claim) -> Box { if (c) { Box::Kept(a) } else { let o = shut(a); Box::Gone(u8(3)) } }
sum Three { A, B, C }
'''
E0='let o0 = shut(a); '
V={'Claim':('Claim','a','shut(%s)'),
 'known':('Cabinet','Cabinet::Sealed(a)','close(%s)'),'none':('Cabinet','{ '+E0+'Cabinet::Vacant }','close(%s)'),
 'sum':('Cabinet','if (c) { Cabinet::Sealed(a) } else { '+E0+'Cabinet::Vacant }','close(%s)'),
 'const':('Cabinet','if (true) { Cabinet::Sealed(a) } else { '+E0+'Cabinet::Vacant }','close(%s)'),
 'const none':('Cabinet','if (false) { Cabinet::Sealed(a) } else { '+E0+'Cabinet::Vacant }','close(%s)'),
 'Box kept':('Box','Box::Kept(a)','bclose(%s)'),'Box gone':('Box','{ '+E0+'Box::Gone(u8(3)) }','bclose(%s)'),
 'Box two':('Box','if (c) { Box::Kept(a) } else { '+E0+'Box::Gone(u8(3)) }','bclose(%s)'),
 'Box three':('Box','if (c) { Box::Kept(a) } else { '+E0+'if (d) { Box::Lost } else { Box::Gone(u8(3)) } }','bclose(%s)'),
 'Box empty':('Box','{ '+E0+'if (d) { Box::Lost } else { Box::Gone(u8(3)) } }','bclose(%s)'),
 'Box made':('Box','make(c, a)','bclose(%s)')}
Y='let o1 = shut(y); '
M={'open':'match open(u8(2)) { Vacant => { %s }, Sealed(y) => { '+Y+'%s }, }',
 'open late':'match open(u8(2)) { Vacant => { %s }, Sealed(y) => { let r = %s; '+Y+'r }, }',
 'bound':'{ let q = open(u8(2)); match q { Vacant => { %s }, Sealed(y) => { '+Y+'%s }, } }',
 'swapped':'match open(u8(2)) { Sealed(y) => { '+Y+'%s }, Vacant => { %s }, }',
 'known':'match Cabinet::Vacant { Vacant => { %s }, Sealed(y) => { '+Y+'%s }, }',
 'alloc':'match try_allocate_one<Letter>() { None => { %s }, Some(h) => { let OneBacking { allocation: m, raw: w } = h; deallocate(m, w); %s }, }',
 'option':'match (if (d) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }) { None => { %s }, Some(v) => { %s }, }',
 'option let':'{ let t = if (d) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; match t { None => { %s }, Some(v) => { %s }, } }',
 'box':'match open(u8(2)) { Vacant => { %s }, Sealed(y) => { match make(d, y) { Gone(v) => { %s }, Kept(z) => { let o1 = shut(z); %s }, Lost => { %s }, } }, }',
 'nested':'match open(u8(2)) { Vacant => { %s }, Sealed(y) => { match open(u8(3)) { Vacant => { '+Y+'%s }, Sealed(x) => { '+Y+'let o2 = shut(x); %s }, } }, }',
 'return':'match open(u8(2)) { Vacant => { let o5 = END; return o5; }, Sealed(y) => { '+Y+'%s }, }',
 'if in':'match open(u8(2)) { Vacant => { if (d) { %s } else { %s } }, Sealed(y) => { '+Y+'%s }, }'}
def pl(t,v,end,m):
    f=lambda k: m.replace('END',end%k).replace('%s',k)
    yield 'place',f"let k = {v}; let j = {f('k')}; {end%'j'}",''
    yield 'twice',f"let k = {v}; let j = {f('k')}; let i = {f('j')}; {end%'i'}",''
    yield 'straight',f"let k = {v}; {end%('{ '+f('k')+' }')}",''
    yield 'function',f"let k = {v}; {end%'mid(k, c, d)'}",f"fn mid(k: {t}, c: bool, d: bool) -> {t} {{ {f('k')} }}\n" if 'END' not in m else None
    yield 'loop',f"let s = {v}; let j = loop (k = s, i = u8(0)) {{ if (i >= u8(3)) {{ break k; }} else {{ unit }}; let n = {f('k')}; continue(n, i + u8(1)); }}; {end%'j'}",''
    yield 'relayed',f"let k = {v}; let j = {m.replace('END',end%'k').replace('%s','same(k)')}; {end%'j'}",f"fn same(k: {t}) -> {t} {{ k }}\n"
    yield 'then if',f"let k = {v}; let j = {f('k')}; let i = if (d) {{ j }} else {{ j }}; {end%'i'}",''
    yield 'then out',f"let k = {v}; let j = {f('k')}; if (c) {{ {end%'j'} }} else {{ let e = {end%'j'}; e }}",''
    yield 'leak',f"let k = {v}; let j = {f('k')}; u8(1)",''
    yield 'again',f"let k = {v}; let j = {f('k')}; let o9 = {end%'j'}; {end%'k'}",''
L=[]
for (vn,(t,v,end)),(mn,m) in itertools.product(V.items(),M.items()):
    for pn,body,h in pl(t,v,end,m):
        if h is None: continue
        L.append(((vn,mn,pn),H+h+'export(c) fn go(c: bool, d: bool) -> u8 { match open(u8(2)) { Vacant => { u8(0) }, Sealed(a) => { '+body+' }, } }\n'+g.TAIL))
if __name__=='__main__':
    L=L[int(sys.argv[1])::int(sys.argv[2])]; K=sys.argv[3:]; c=collections.Counter(); ex=collections.defaultdict(list)
    def go(e): return e,[run.run(k,e[1]) for k in K]
    with ThreadPoolExecutor(2) as p:
        for e,R in p.map(go,L):
            s=''.join('o' if r[0]==0 and r[1]==0 else 'X' if (r[0]==0)!=(r[1]==0) else '-' for r in R); bad=e[0][2] in('leak','again'); c['bad' if bad else 'good',s]+=1
            r=R[-1]
            if s[-1]=='X' or 'INTERNAL' in r[2] or (s[0]=='o' and s[-1]!='o') or (s[-1]=='o' and r[3]!='動いた'): ex[s,r[2],r[3][:40]].append(e[0])
            if bad and s[-1]=='o': ex['bad accepted'].append(e[0])
    print(dict(c)); [print(k,len(v),v[:12]) for k,v in ex.items()]
