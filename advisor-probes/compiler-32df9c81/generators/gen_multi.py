"""k nodes, each inserted or not at run time, then always removed (head stays valid)."""
import os,sys
out=sys.argv[1]; src=open(sys.argv[2]).read()
lib=src[:src.index('fn main()')]
N0='Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(%d) }'
def prog(k,mode):
    P=', '.join(f'c{i}: bool' for i in range(k))
    s=lib+f'fn run({P}) -> unit {{\n'
    s+='match try_allocate_one<Node>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let ah = allocation; let sh = into_slot<Node>(raw); let d = lifetime_domain();\n'
    s+=f'let head = loan_read(d) {{ |z| initialize(sh, {N0%1}, z) }};\n'
    for i in range(k):
        s+=f'match try_allocate_one<Node>() {{ None => {{ unit }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; let a{i} = allocation; let s{i} = into_slot<Node>(raw);\nlet n{i} = loan_read(d) {{ |z| initialize(s{i}, {N0%(i+2)}, z) }};\n'
    ins=lambda i:f'if (c{i}) {{ loan_read(d) {{ |z| insert_after(n{i}, head, z) }} }} else {{ unit }};\n'
    rem=lambda i:f'loan_read(d) {{ |z| remove(n{i}, z) }};\n'
    end=lambda i:f'let e{i} = loan_exclusive_read(d) {{ |z| destroy(n{i}, z) }}; deallocate(a{i}, erase_slot<Node>(e{i}));\n'
    see='loan_read(d) { |z| let v = next_payload(head, z); unit };\n'
    if mode=='all':      # all live at once
        s+=''.join(map(ins,range(k)))+see
        tail=[('' if (mode=='x') else rem(i))+end(i) for i in range(k)]
    elif mode=='missing': # last removal forgotten
        s+=''.join(map(ins,range(k)))+see
        tail=[(rem(i) if i else '')+end(i) for i in range(k)]
    # innermost node ends first
    for i in reversed(range(k)): s+=tail[i]+'unit }, };\n'
    s+='let last = loan_read(d) { |z| next_payload(head, z) }; let eh = loan_exclusive_read(d) { |z| destroy(head, z) }; deallocate(ah, erase_slot<Node>(eh)); finalize_domain(d); unit }, }\n}\n'
    return s+'fn main() -> unit { run('+', '.join(['chance()']*k)+'); unit }\n'
for k in range(1,7):
    open(f'{out}/insert_{k}_ok.nl','w').write(prog(k,'all'))
    open(f'{out}/insert_{k}_missing_BAD.nl','w').write(prog(k,'missing'))
