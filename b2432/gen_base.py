# parametric generator: N nodes in one domain, L links, doubly linked insert/remove
import subprocess,re,sys
NL='/tmp/b/newlangc'
def chk(t,name='x'):
    p='/tmp/w/t/g_%s.nl'%name; open(p,'w').write(t)
    q=subprocess.run([NL,'--check',p],capture_output=True,text=True)
    if q.returncode: 
        l=q.stderr.strip().splitlines()[0]; return 'CHECK '+l.split('.nl:')[1][:150]
    q=subprocess.run([NL,p],capture_output=True,text=True)
    return 'NATIVE' if q.returncode==0 else 'C17 '+q.stderr.strip()[:160]
def prog(n,struct,init,body,helpers='',ty='Node',onedom=True):
    # body(level) placed after all allocated; cleanup generic
    ind='  '
    def clean(k):
        s=''
        for i in reversed(range(k)):
            s+=f'let e{i} = loan_exclusive_read(life) {{ |z| destroy(p{i}, z) }}; let f{i} = erase_slot<{ty}>(e{i}); deallocate(al{i}, f{i});\n'
        return s+'finalize_domain(life); unit'
    def lvl(i):
        if i==n: return body+'\n'+clean(n)
        none='unit' if i==0 else clean(i)
        dom='let life = lifetime_domain();\n' if i==0 else ''
        return f'''match try_allocate_one<{ty}>() {{ None => {{ {none} }}, Some(g{i}) => {{
{dom}let OneBacking {{ allocation, raw }} = g{i}; let al{i} = allocation; let v{i} = into_slot<{ty}>(raw);
let p{i} = loan_read(life) {{ |s| initialize(v{i}, {init(i)}, s) }};
{lvl(i+1)} }}, }}'''
    return f'{struct}\n{helpers}\nfn main() -> unit {{\n{lvl(0)}\n}}\n'
O='Option<ptr<Node>>'
def node(links,pay='payload: u8',pv='payload: u8(%d)'):
    return ('struct Node { '+', '.join(f'{l}: {O}' for l in links)+(', '+pay if pay else '')+' }',
      lambda i:'Node { '+', '.join(f'{l}: {O}::None' for l in links)+(', '+(pv%(i+1) if '%' in pv else pv) if pay else '')+' }')
def wr(p,f,v): return f'let _w{abs(hash((p,f,v)))%9999} = loan_read(life) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@{f}, {v}) }};\n'
