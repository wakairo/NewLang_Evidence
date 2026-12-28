"""`ptr` を受けた関数の中とくり返しで使う `unchecked ref_from_ptr` の例（#2557）。
使い方: python3 unchecked.py NEWLANGC [出力先]
ok は受理すべき例、bad は断るべき例。今の答えと断る理由を並べて出す。
two=True の `p` は、2つのDomainのどちらのnodeか、検査が決められない。"""
import subprocess,re,sys,os
N=sys.argv[1]; O=sys.argv[2] if len(sys.argv)>2 else 'unchecked-out'; os.makedirs(O,exist_ok=True)
L='struct L { next: Option<ptr<L>>, k: u8 }\n'
D='ref<read,LifetimeDomain>'
FREE=lambda x,d:f'let {x}e = loan_exclusive_read({d}) {{ |z| destroy({x}, z) }}; let {x}f = erase_slot<L>({x}e);'
# 1つのDomainに b→a とつないだ2つのnode（two_domains なら b は別のDomain）
def prog(h,use,two=False,after='',end_b_first=''):
    e='e' if two else 'd'
    return L+h+f'''export(c) fn work(n: usize) -> unit {{
    let d = lifetime_domain(); {'let e = lifetime_domain();' if two else ''}
    match try_allocate_one<L>() {{
        None => {{ {'finalize_domain(e);' if two else ''} finalize_domain(d); }},
        Some(g) => {{
            let OneBacking {{ allocation: aa, raw: ar }} = g;
            let sa = into_slot<L>(ar);
            let a = loan_read(d) {{ |s| initialize(sa, L {{ next: Option<ptr<L>>::None, k: u8(1) }}, s) }};
            match try_allocate_one<L>() {{
                None => {{ {FREE('a','d')} {'finalize_domain(e);' if two else ''} finalize_domain(d); deallocate(aa, af); }},
                Some(h) => {{
                    let OneBacking {{ allocation: ba, raw: br }} = h;
                    let sb = into_slot<L>(br);
                    let b = loan_read({e}) {{ |s| initialize(sb, L {{ next: Option<ptr<L>>::Some(a), k: u8(2) }}, s) }};
                    {end_b_first or ''}
                    {use}
                    {'' if end_b_first else FREE('b',e)} {FREE('a','d')}
                    {'finalize_domain(e);' if two else ''} finalize_domain(d); deallocate(ba, bf); deallocate(aa, af);
                }},
            }}
        }},
    }}
}}
'''
ONE=f'fn key(p: ptr<L>, s: {D}) -> u8 {{ let r = unchecked ref_from_ptr(read, p, s); read(r@k) }}\n'
WALK=f'''fn count(head: Option<ptr<L>>, s: {D}) -> usize {{
    loop (cur = head, n = usize(0)) {{
        match cur {{
            None => {{ break n; }},
            Some(p) => {{ assert(n < usize(1000)); let r = unchecked ref_from_ptr(read, p, s); continue(read(r@next), n + usize(1)); }},
        }}
    }}
}}
'''
HAS=f'''fn has(head: Option<ptr<L>>, s: {D}, k: u8) -> bool {{
    loop (cur = head) {{
        match cur {{
            None => {{ break false; }},
            Some(p) => {{ let r = unchecked ref_from_ptr(read, p, s); if (read(r@k) == k) {{ break true; }} else {{ continue(read(r@next)); }} }},
        }}
    }}
}}
'''
U=lambda c:f'let x = loan_read(d) {{ |s| {c} }};'
P='let p = if (n < usize(2)) { a } else { b }; '
ok={
'direct':prog('',P+U('let r = unchecked ref_from_ptr(read, p, s); read(r@k)'),two=True),
'key-known':prog(ONE,U('key(b, s)')),
'key-checked-twin':prog(ONE.replace('unchecked ',''),U('key(b, s)')),
'link-then-key':prog(ONE,U('let r = ref_from_ptr(read, b, s); match read(r@next) { None => { u8(0) }, Some(q) => { key(q, s) }, }')),
'walk':prog(WALK,U('count(Option<ptr<L>>::Some(b), s)')),
'has':prog(HAS,U('has(Option<ptr<L>>::Some(b), s, u8(1))')),
'ref-param':prog('fn k2(q: ref<read,L>) -> u8 { read(q@k) }\n',P+U('let r = unchecked ref_from_ptr(read, p, s); k2(r)'),two=True),
}
bad={
'ended':prog(ONE,U('key(b, s)'),end_b_first=FREE('b','d')),
'ended-direct':prog('',U('let r = unchecked ref_from_ptr(read, b, s); read(r@k)'),end_b_first=FREE('b','d')),
'other-domain':prog(ONE,U('key(b, s)'),two=True),
'other-domain-walk':prog(WALK,U('count(Option<ptr<L>>::Some(b), s)'),two=True),
'ended-walk':prog(WALK,U('count(Option<ptr<L>>::Some(b), s)'),end_b_first=FREE('b','d')),
'launder-ptr':prog(f'fn same(p: ptr<L>, s: {D}) -> ptr<L> {{ let r = unchecked ref_from_ptr(read, p, s); ptr_from_ref(r) }}\n',P+U('same(p, s)'),two=True),
'launder-callee':prog('fn back(q: ref<read,L>) -> ptr<L> { ptr_from_ref(q) }\n',P+U('let r = unchecked ref_from_ptr(read, p, s); back(r)'),two=True),
'launder-callee-known':prog('fn back(q: ref<read,L>) -> ptr<L> { ptr_from_ref(q) }\n',P+U('let r = unchecked ref_from_ptr(read, p, s); let q = back(r); let t = ref_from_ptr(read, q, s); read(t@k)'),two=True),
'then-checked':prog(f'fn twice(p: ptr<L>, s: {D}) -> u8 {{ let r = unchecked ref_from_ptr(read, p, s); let t = ref_from_ptr(read, p, s); read(t@k) }}\n',P+U('twice(p, s)'),two=True),
'then-write':prog(f'fn put(p: ptr<L>, s: {D}) -> unit {{ let r = unchecked ref_from_ptr(read, p, s); let w = ref_from_ptr(write, p, s); store(w@k, u8(3)); }}\n',P+U('put(p, s)'),two=True),
'write-mode':prog(ONE.replace('read, p','write, p'),P+U('key(p, s)')),
'then-destroy-known':prog('',P+U('let r = unchecked ref_from_ptr(read, p, s); read(r@k)')+' '+FREE('p','d').replace('pe','xe').replace('pf','xf')),
'escape':prog('',P+U('unchecked ref_from_ptr(read, p, s)')),
'destroy-while-ref':prog('',P+'let x = loan_read(d) { |s| let r = unchecked ref_from_ptr(read, p, s); let w = loan_exclusive_read(d) { |z| destroy(a, z) }; read(r@k) };'),
'payload-ref-then-reset':prog('',P+U('let r = unchecked ref_from_ptr(read, p, s); let w = ref_from_ptr(write, b, s); match r@next { None => { u8(0) }, Some(v) => { store(w@next, Option<ptr<L>>::None); let z = read(v); u8(1) }, }'),two=True),
}
for kind,s in(('ok',ok),('bad',bad)):
    print('##',kind)
    for n,t in s.items():
        f=f'{O}/{kind}-{n}.nl'; open(f,'w').write(t)
        r=subprocess.run([N,'--check',f],capture_output=True,text=True); m=re.search(r'(\w+\.nl:)?(\d+:\d+)?[^\n]*error[^\n]*',r.stdout+r.stderr)
        print(f'{n:24}','受理' if r.returncode==0 else m.group(0)[-190:])
