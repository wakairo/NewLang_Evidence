"""The same mistake with the other types a field can have (bool, u32, i32, a plain product)."""
import subprocess,os; os.makedirs('/tmp/carried_types',exist_ok=True)
def prog(ty,init,new,use,decl=''):
    return f'''{decl}struct Page {{ v: u8 }}
struct Own {{ at: ptr<Page>, mem: Allocation, life: LifetimeDomain, n: {ty} }}
export(c) fn go(n: usize, m: usize) -> u8 {{
  let g = match try_allocate_one<Page>() {{ None => {{ return u8(0); }}, Some(x) => {{ x }}, }};
  let OneBacking {{ allocation: m0, raw: w0 }} = g; let l0 = lifetime_domain(); let t0 = into_slot<Page>(w0);
  let p0 = loan_read(l0) {{ |s| initialize(t0, Page {{ v: u8(9) }}, s) }};
  let z = loop (i = usize(0), k = Own {{ at: p0, mem: m0, life: l0, n: {init} }}) {{
    if (i >= n) {{ break k; }} else {{ unit }};
    let Own {{ at, mem, life, n: old }} = k;
    continue(i + usize(1), Own {{ at: at, mem: mem, life: life, n: {new} }});
  }};
  let Own {{ at, mem, life, n: last }} = z;
  let e = loan_exclusive_read(life) {{ |x| destroy(at, x) }}; deallocate(mem, erase_slot<Page>(e)); finalize_domain(life);
  {use}
}}
'''
Z='let big = { m % usize(200) } + usize(100); '
cases={
'bool':prog('bool','false','i == usize(3)','if (last) { u8({ m % usize(200) }) + u8(200) } else { u8(1) }'),
'bool-right':prog('bool','false','i == usize(3)','if (last) { u8(2) } else { u8(1) }'),
'u32':prog('u32','u32(1)','u32({ i % usize(200) })','u8(last)'),
'i32':prog('i32','i32(1)','i32(0)','let d = i32(100) / last; if (d > i32(0)) { u8(1) } else { u8(2) }'),
'pair':prog('Pair','Pair { a: u8(1), b: u8(2) }','Pair { a: u8({ i % usize(200) }), b: u8(2) }','last@a + u8(240)','struct Pair { a: u8, b: u8 }\n'),
'option':prog('Option<u8>','None','Some(u8({ i % usize(200) }))','match last { None => { u8(1) }, Some(x) => { x + u8(200) }, }'),
'option-dead':prog('Option<u8>','Some(u8(3))','None','match last { None => { u8({ m % usize(200) }) + u8(200) }, Some(x) => { u8(1) }, }'),
'sum':prog('Kind','A','B','match last { A => { u8(1) }, B => { u8({ m % usize(200) }) + u8(200) }, }','sum Kind { A, B }\n'),
}
for n,t in cases.items():
    open(f'/tmp/carried_types/{n}.nl','w').write(t)
    for v in('p3','j1'):
        p=subprocess.run(['/tmp/s19/'+v,'--check',f'/tmp/carried_types/{n}.nl'],capture_output=True,text=True); print(n,v,p.returncode,p.stderr.split('\n')[0][-170:])
