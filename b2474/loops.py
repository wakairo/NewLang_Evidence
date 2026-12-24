import spec,os
S='struct N { v: u16, next: Option<ptr<N>>, prev: Option<ptr<N>> }\n'
O='Option<ptr<N>>'
def prog(body): return S+f'''fn run(c: bool, n: usize) -> unit {{
 match try_allocate_one<N>() {{ None => {{ unit }}, Some(g1) => {{
  let OneBacking {{ allocation, raw }} = g1; let ap = allocation; let sp = into_slot<N>(raw); let d = lifetime_domain();
  let p = loan_read(d) {{ |z| initialize(sp, N {{ v: u16(1), next: {O}::None, prev: {O}::None }}, z) }};
  {body}
  let ep = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }}, }}
}}
fn main() -> unit {{ run(true, usize(3)); run(false, usize(0)); unit }}
'''
def step(e): return f'if (i < usize(3)) {{ continue({e}, i + usize(1)); }} else {{ break i; }}'
T={
'counter only':'let t = loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { break i; } };',
'ptr carried, never changed':f'let t = loop (q = p, i = usize(0)) {{ {step("q")} }};',
'ptr carried, same original written again':f'let t = loop (q = p, i = usize(0)) {{ {step("p")} }};',
'link carried, never changed':f'let t = loop (q = {O}::Some(p), i = usize(0)) {{ {step("q")} }};',
'link carried, None':f'let t = loop (q = {O}::Some(p), i = usize(0)) {{ {step(O+"::None")} }};',
'link carried and followed, never changed':f'let t = loan_read(d) {{ |z| loop (q = {O}::Some(p), i = usize(0)) {{ match q {{ None => {{ break i; }}, Some(x) => {{ let r = ref_from_ptr(read, x, z); let y = read(r@v); {step("q")} }}, }} }} }};',
'walk: link replaced by the field read':f'let t = loan_read(d) {{ |z| loop (q = {O}::Some(p), i = usize(0)) {{ match q {{ None => {{ break i; }}, Some(x) => {{ let r = ref_from_ptr(read, x, z); {step("read(r@next)")} }}, }} }} }};',
'node allocated and freed in each round, no carry':f'let t = loop (i = usize(0)) {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; let a2 = allocation; let s2 = into_slot<N>(raw); let q = loan_read(d) {{ |z| initialize(s2, N {{ v: u16(2), next: {O}::None, prev: {O}::None }}, z) }}; let e2 = loan_exclusive_read(d) {{ |z| destroy(q, z) }}; deallocate(a2, erase_slot<N>(e2)); unit }}, }}; if (i < usize(3)) {{ continue(i + usize(1)); }} else {{ break i; }} }};',
}
spec.N='/home/user/w/base/build/newlangc'
for k,b in T.items(): print(k,'|',spec.run(prog(b))[:110])
