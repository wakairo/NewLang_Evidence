"""The ref of an element, handed to a function (#2596). usage: elem.py NEWLANGC..."""
import sys,subprocess,os
A='export(c) fn go(c: bool) -> u32 { let x = Array<u32,4>{u32(0),u32(1),u32(2),u32(3)}; loan_%s(x) { |r| let t = array_span(r); let y = element(t, usize(2)); %s } }\n'
H='export(c) fn go(c: bool) -> u32 { match try_heap_array<u32>(usize(4)) { None => { u32(0) }, Some(x) => { let z = loan_%s(x) { |r| let t = array_span(r); let y = element(t, usize(2)); %s }; release_heap(x); z }, } }\n'
F={'u32':('fn f(p: ref<read,u32>, c: bool) -> u32 { read(p) }\n','read','f(y, c)'),
'bool':('fn f(p: ref<read,u32>, c: bool) -> bool { read(p) == u32(2) }\n','read','if (f(y, c)) { u32(1) } else { u32(0) }'),
'unit, write':('fn f(p: ref<write,u32>, c: bool) -> unit { store(p, u32(1)) }\n','write','f(y, c); read(y)'),
'Option':('fn f(p: ref<read,u32>, c: bool) -> Option<u32> { if (c) { Option<u32>::Some(read(p)) } else { Option<u32>::None } }\n','read','match f(y, c) { None => { u32(6) }, Some(v) => { v }, }'),
'struct':('struct T { v: u32, ok: bool }\nfn f(p: ref<read,u32>, c: bool) -> T { T { v: read(p), ok: c } }\n','read','let t2 = f(y, c); t2@v'),
'u32, struct argument':('struct T { v: u32, ok: bool }\nfn f(p: ref<read,u32>, t: T) -> u32 { read(p) }\n','read','f(y, T { v: u32(1), ok: c })'),
'Option, whole array':('fn f(p: ref<read,Array<u32,4>>, c: bool) -> Option<u32> { if (c) { Option<u32>::Some(read(element(array_span(p), usize(2)))) } else { Option<u32>::None } }\n','read','match f(r, c) { None => { u32(6) }, Some(v) => { v }, }')}
for n,(f,m,u) in F.items():
    o=[]
    for s in(f+A%(m,u),f+H%(m,u)):
        for v in sys.argv[1:]:
            open('/tmp/m/_.nl','w').write(s); r=subprocess.run([v,'--check','/tmp/m/_.nl'],capture_output=True,text=True)
            o.append('accept' if r.returncode==0 else (r.stderr+r.stdout).split(']')[0].split('[')[-1])
    print(n,'| fixed array, HeapArray:',o)
