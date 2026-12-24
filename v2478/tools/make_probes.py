"""変更2の停止を切り分ける小片（最初の停止を見てから作った）。python3 -I make_probes.py ROOT"""
import pathlib, sys
R = pathlib.Path(sys.argv[1]); O = R / 'pank/probes'
def rep(t, *p):
    for a, b in p:
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    return t
vb = (R / 'pank/ch2/fn_vb.nl').read_text()
EV = vb[vb.index('fn evict'):vb.index('fn next_payload')]
put = lambda n, t: (O / n).write_text(t)
put('vb_no_middle.nl', rep(vb, (EV, ''), ('= evict(b,', '= remque(b,')))
put('vb_middle_bound.nl', rep(vb, ('    remque(e, owner, life)\n', '    let after = remque(e, owner, life);\n    after\n')))
HEAD = 'struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }\n'
ALLOC = '''fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(grant) => {
            let life = lifetime_domain();
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<Node>(raw);
            let p = loan_read(life) { |s| initialize(empty, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(1) }, s) };
            CALL
            unit
        },
    }
}
'''
FREE = '''    let vacant = loan_exclusive_read(life) { |ending| destroy(e, ending) };
    deallocate(owner, erase_slot<Node>(vacant));
'''
REL = 'fn release(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> '
put('one_finalize.nl', HEAD + REL + 'unit {\n' + FREE + '    finalize_domain(life)\n}\n' + ALLOC.replace('CALL', 'release(p, allocation, life);'))
put('one_return_domain.nl', HEAD + REL + 'LifetimeDomain {\n' + FREE + '    life\n}\n' + ALLOC.replace('CALL', 'let left = release(p, allocation, life);\n            finalize_domain(left);'))
put('one_return_domain_forward.nl', HEAD + REL + 'LifetimeDomain {\n' + FREE + '    life\n}\nfn middle(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> LifetimeDomain {\n    release(e, owner, life)\n}\n' + ALLOC.replace('CALL', 'let left = middle(p, allocation, life);\n            finalize_domain(left);'))
put('one_exclusive_ref.nl', HEAD + 'fn release(e: ptr<Node>, owner: Allocation, ending: exclusive ref<read,LifetimeDomain>) -> unit {\n    let vacant = destroy(e, ending);\n    let full = erase_slot<Node>(vacant);\n    deallocate(owner, full)\n}\n' + ALLOC.replace('CALL', 'loan_exclusive_read(life) { |ending| release(p, allocation, ending) };\n            finalize_domain(life);'))
put('one_product_domain_u8.nl', HEAD + 'struct Evicted { life: LifetimeDomain, seen: u8 }\n' + REL + 'Evicted {\n' + FREE + '    Evicted { life: life, seen: u8(1) }\n}\n' + ALLOC.replace('CALL', 'let Evicted { life, seen } = release(p, allocation, life);\n            assert(seen == u8(1));\n            finalize_domain(life);'))
put('product_domain_only.nl', 'struct Kept { life: LifetimeDomain }\nfn main() -> unit {\n    let d = lifetime_domain();\n    let k = Kept { life: d };\n    let Kept { life } = k;\n    finalize_domain(life);\n    unit\n}\n')
put('product_domain_u8.nl', 'struct Kept { life: LifetimeDomain, seen: u8 }\nfn main() -> unit {\n    let d = lifetime_domain();\n    let k = Kept { life: d, seen: u8(1) };\n    let Kept { life, seen } = k;\n    assert(seen == u8(1));\n    finalize_domain(life);\n    unit\n}\n')
put('product_allocation_u8.nl', 'struct Kept { owner: Allocation, seen: u8 }\nfn main() -> unit {\n    match try_allocate_one<u8>() {\n        None => { unit },\n        Some(grant) => {\n            let OneBacking { allocation, raw } = grant;\n            let k = Kept { owner: allocation, seen: u8(1) };\n            let Kept { owner, seen } = k;\n            assert(seen == u8(1));\n            deallocate(owner, raw);\n            unit\n        },\n    }\n}\n')
put('domain_echo.nl', 'fn echo(life: LifetimeDomain) -> LifetimeDomain { life }\nfn main() -> unit {\n    let d = lifetime_domain();\n    let e = echo(d);\n    finalize_domain(e);\n    unit\n}\n')
