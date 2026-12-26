import subprocess,itertools,re
S='struct Hdr { name: usize, name_len: usize }\n'
V='Hdr { name: usize(1), name_len: usize(2) }'
B={
'whole-write':f'fn set(h: span<write,Hdr>, i: usize) -> unit {{ if (i < len(h)) {{ store(element(h, i), {V}); }} else {{ unit }} }}',
'whole-write-param':'fn set(h: span<write,Hdr>, i: usize, v: Hdr) -> unit { if (i < len(h)) { store(element(h, i), v); } else { unit } }',
'whole-write-let':f'fn set(h: span<write,Hdr>, i: usize) -> unit {{ if (i < len(h)) {{ let v = {V}; store(element(h, i), v); }} else {{ unit }} }}',
'whole-write-assert':f'fn set(h: span<write,Hdr>, i: usize) -> unit {{ assert(i < len(h)); store(element(h, i), {V}); }}',
'whole-write-bool':f'fn set(h: span<write,Hdr>, i: usize) -> bool {{ if (i < len(h)) {{ store(element(h, i), {V}); true }} else {{ false }} }}',
'whole-write-usize':f'fn set(h: span<write,Hdr>, i: usize) -> usize {{ if (i < len(h)) {{ store(element(h, i), {V}); usize(1) }} else {{ usize(0) }} }}',
'num-write':'fn set(h: span<write,usize>, i: usize) -> unit { if (i < len(h)) { store(element(h, i), usize(1)); } else { unit } }',
'whole-read':'fn set(h: span<read,Hdr>, i: usize) -> usize { if (i < len(h)) { let Hdr { name, name_len } = read(element(h, i)); name } else { usize(0) } }',
}
def call(k):
    r='read' if k=='whole-read' else 'write'
    init=f'Array<Hdr,2>{{{V}, {V}}}' if k!='num-write' else 'Array<usize,2>{usize(1), usize(2)}'
    v=', '+V if 'param' in k else ''
    return f'fn main() -> unit {{ let a = {init}; loan_{r}(a) {{ |r| set(array_span(r), usize(1){v}); }}; unit }}'
for k,b in B.items():
    for mn,m in(('empty','fn main() -> unit { unit }'),('call',call(k)),('call+assert','fn z(a: usize) -> usize { assert(a < usize(9)); a }\n'+call(k))):
        out=[]
        open('t.nl','w').write(S+b+'\n'+m+'\n')
        for v in('old','new'):
            q=subprocess.run([f'/tmp/w/{v}/b/newlangc','t.nl'],capture_output=True,text=True)
            t='C' if q.returncode==0 else re.search(r'\[(.*?)\]',q.stderr)[1]
            if t=='C':
                open('t.c','w').write(q.stdout); g=subprocess.run(['gcc-14','-std=c17','-w','-c','t.c','-o','t.o'],capture_output=True,text=True); t='C ok' if g.returncode==0 else 'C FAILS'
            out.append(t)
        print(f'{k:20}{mn:12}',*out,sep=' | ')
