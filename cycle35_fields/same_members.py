import subprocess,itertools,sys,os
sys.path.insert(0,'/home/user/c35'); import nestrand as N
D='let T { y, a, d, k } = o; '
def put(v,k): return f'T {{ y: y{v}, a: a{v}, d: d{v}, k: {k} }}'
def op(v,e): return f'let T {{ y: y{v}, a: a{v}, d: d{v}, k: k{v} }} = {e}; '
# how the iteration joins / leaves; `bad` is put in k by the continue
S={
 'one break':      'if (i < n) { '+op(1,'o')+'continue('+put(1,'BAD')+', i + usize(1)); } else { break o; }',
 'two breaks':     'if (i < n) { '+op(1,'o')+'continue('+put(1,'BAD')+', i + usize(1)); } else { if (c) { break o; } else { break o; } }',
 'break, new':     'if (i < n) { '+op(1,'o')+'continue('+put(1,'BAD')+', i + usize(1)); } else { if (c) { break o; } else { match make(usize(0)) { Got(m) => { done(o); break m; }, No => { break o; }, } } }',
 'if inside':      'if (i < n) { let p = if (c) { o } else { o }; '+op(1,'p')+'USE1 continue('+put(1,'BAD')+', i + usize(1)); } else { break o; }',
 'if inside, new': 'if (i < n) { let p = if (c) { o } else { match make(usize(0)) { Got(m) => { done(o); m }, No => { o }, } }; '+op(1,'p')+'USE1 continue('+put(1,'BAD')+', i + usize(1)); } else { break o; }',
 'if at the end':  'if (i < n) { '+op(1,'o')+'continue('+put(1,'BAD')+', i + usize(1)); } else { let p = if (c) { o } else { o }; break p; }',
 'if at the end, new': 'if (i < n) { '+op(1,'o')+'continue('+put(1,'BAD')+', i + usize(1)); } else { let p = if (c) { o } else { match make(usize(0)) { Got(m) => { done(o); m }, No => { o }, } }; break p; }',
 'match at the end': 'if (i < n) { '+op(1,'o')+'continue('+put(1,'BAD')+', i + usize(1)); } else { let p = match try_heap_array<u8>(usize(1)) { None => { o }, Some(h2) => { release_heap(h2); o }, }; break p; }',
 'inner loop':     'if (i < n) { '+op(1,'o')+'continue('+put(1,'BAD')+', i + usize(1)); } else { let p = loop (j = usize(0)) { if (j < n) { continue(j + usize(1)); } else { break o; } }; break p; }',
 'replaced too':   'if (i < n) { if (c) { '+op(1,'o')+'continue('+put(1,'BAD')+', i + usize(1)); } else { match make(usize(0)) { Got(m) => { done(o); continue(m, i + usize(1)); }, No => { break o; }, } } } else { let p = if (c) { o } else { o }; break p; }',
}
W=lambda v:f'loan_write({v}) {{ |w| store(w@k, BAD) }}; '
S.update({
 'store, no loop':      'if (i < n) { let p = if (c) { '+W('o')+'o } else { o }; break p; } else { break o; }',
 'store, continue':     'if (i < n) { '+W('o')+'continue(o, i + usize(1)); } else { break o; }',
 'store, break':        'if (i < n) { '+W('o')+'break o; } else { break o; }',
 'store, one arm':      'if (i < n) { if (c) { '+W('o')+'continue(o, i + usize(1)); } else { continue(o, i + usize(1)); } } else { break o; }',
 'store, match':        'let p = match try_heap_array<u8>(usize(1)) { None => { o }, Some(h2) => { release_heap(h2); '+W('o')+'o }, }; break p;',
 'store, inner loop':   'if (i < n) { let p = loop (x = o, j = usize(0)) { if (j < n) { '+W('x')+'continue(x, j + usize(1)); } else { break x; } }; break p; } else { break o; }',
 'store, inner, new':   'if (i < n) { let p = loop (x = o, j = usize(0)) { if (j < n) { if (c) { '+W('x')+'continue(x, j + usize(1)); } else { match make(usize(0)) { Got(m) => { done(x); continue(m, j + usize(1)); }, No => { break x; }, } } } else { break x; } }; break p; } else { break o; }',
 'store, if new':       'if (i < n) { let p = if (c) { '+W('o')+'o } else { match make(usize(0)) { Got(m) => { done(o); m }, No => { o }, } }; continue(p, i + usize(1)); } else { break o; }',
})
PRE=S.copy()
for k in ('store, no loop','store, match','store, inner loop'): pass
def prog(body,bad):
    use=lambda k,z:f'let {z} = loan_read(h) {{ |r| read(element(array_span(r), {k})) }}; '
    return N.KHEAD+f'''fn go(s: T, n: usize, c: bool) -> unit {{ let T {{ y, a, d, k }} = s; let q = T {{ y: y, a: a, d: d, k: usize(0) }};
 match try_heap_array<u8>(usize(3)) {{ None => {{ done(q) }}, Some(h) => {{
 let w = loop (o = q, i = usize(0)) {{ {body.replace('BAD',bad).replace('USE1',use('k1','z1'))} }};
 {op(9,'w')}{use('k9','z9')}release_heap(h); done({put(9,'k9')}) }}, }} }}
fn main() -> unit {{ match make(usize(0)) {{ Got(m) => {{ go(m, usize(2), true) }}, No => {{ unit }}, }} }}
'''
B=sys.argv[1:]
print('form',[os.path.dirname(b)[-4:] or b for b in B])
for k,b in S.items():
    r=[]
    for c in B:
        for bad in ('usize(0)','usize(200)'):
            open('/tmp/sm.nl','w').write(prog(b,bad)); p=subprocess.run([c,'--check','/tmp/sm.nl'],capture_output=True,text=True); r.append('ok' if not p.returncode else p.stderr.split('[')[1].split(']')[0] if '[' in p.stderr else p.stderr[:80])
    print(k.ljust(20),r)
