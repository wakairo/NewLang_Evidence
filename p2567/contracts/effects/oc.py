import os
from gen import run
T="sum Way { A, B(u8), C(u8) }\n"
W={
 'none':'unit',
 'loop-self':'loop (k = u8(0)) { if (k < u8(3)) { let v = read(m); store(m, v); continue(k + u8(1)); } else { break unit; } }',
 'loop-replace':'loop (k = u8(0)) { if (k < u8(3)) { let v = replace(m, Way::A); store(m, v); continue(k + u8(1)); } else { break unit; } }',
 'loop-once':'loop (k = u8(0)) { let v = replace(m, Way::A); store(m, v); break unit; }',
 'loop-arm':'loop (k = u8(0)) { if (k < u8(3)) { if (c) { let v = replace(m, Way::A); store(m, v); } else { unit }; continue(k + u8(1)); } else { break unit; } }',
 'if-self':'if (c) { let v = read(m); store(m, v) } else { unit }',
}
S={
 'none':'unit',
 'self':'loop (k = usize(0)) { if (k < len(m)) { let v = read(element(m, k)); store(element(m, k), v); continue(k + usize(1)); } else { break unit; } }',
 'replace':'loop (k = usize(0)) { if (k < len(m)) { let v = replace(element(m, k), Way::A); store(element(m, k), v); continue(k + usize(1)); } else { break unit; } }',
 'once':'if (usize(0) < len(m)) { let v = read(element(m, usize(0))); store(element(m, usize(0)), v) } else { unit }',
}
def go(kind,name,src):
    r={l:run(src,l) for l in('FF','11','10')}
    os.environ['NL_DIFF']='1'; r['diff']=run(src,'11'); del os.environ['NL_DIFF']
    bad=r['FF'][0]!='ok' and r['diff'][0]=='ok'
    if bad: open(f'bad-{kind}-{name}.nl','w').write(src)
    print(f'{kind:7}{name:14}',{k:v[0] for k,v in r.items()},r['11'][1],'<<< MISS' if bad else '')
for n,b in W.items():
    go('ref',n,T+f'fn f(m: ref<write,Way>, c: bool) -> unit {{ {b} }}\nfn main() -> unit {{ let w = Way::B(u8(5)); loan_write(w) {{ |m| match m {{ A => {{ unit }}, B(v) => {{ f(m, true); store(v, u8(7)); unit }}, C(v) => {{ unit }} }} }}; unit }}\n')
A=dict((k,v.replace('len(m)','usize(2)').replace('element(m','element(array_span(m)')) for k,v in S.items())
for n,b in A.items():
    go('array',n,T+f'fn f(m: ref<write,Array<Way,2>>, c: bool) -> unit {{ {b} }}\nfn main() -> unit {{ let w = Array<Way,2>{{Way::B(u8(5)), Way::A}}; loan_write(w) {{ |r| match element(array_span(r), usize(0)) {{ A => {{ unit }}, B(v) => {{ f(r, true); store(v, u8(7)); unit }}, C(v) => {{ unit }} }} }}; unit }}\n')
for n,b in {}.items():
    go('span',n,T+f'fn f(m: span<write,Way>, c: bool) -> unit {{ {b} }}\nfn main() -> unit {{ let w = Array<Way,2>{{Way::B(u8(5)), Way::A}}; loan_write(w) {{ |r| let s = array_span(r); match element(s, usize(0)) {{ A => {{ unit }}, B(v) => {{ f(s, true); store(v, u8(7)); unit }}, C(v) => {{ unit }} }} }}; unit }}\n')
