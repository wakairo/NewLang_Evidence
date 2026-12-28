import subprocess,sys,tempfile,os
D="struct Bag { items: HeapArray<usize>, count: usize }\n"
ZD="fn at(g: span<read,u8>, i: usize) -> u8 { if (i < len(g)) { read(element(g, i)) } else { u8(0) } }\n"
def use(call, pre="", post=""):
    return D and ("fn main() -> unit { match try_heap_array<usize>(usize(4)) { None => { unit }, Some(h) => { let b = Bag { items: h, count: usize(0) }; "
     "let d = Array<u8,2>{u8(1),u8(2)}; "+pre+call+post+" let Bag { items, count } = b; release_heap(items); }, } }\n")
G="loan_read(d) { |dd| loan_write(b) { |w| %s } };"
H="if (n == usize(0)) { return u8(0); } else { unit }; "
CASES={
# name: (ok?, program)
"alias_span":(0,D+"fn f(t: ref<read,Bag>, s: span<write,usize>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (usize(0) < len(s)) { unit } else { return u8(0); }; let i = read(t@count); store(element(s, usize(0)), usize(99)); if (usize(0) < len(array_span(t@items))) { unit } else { return u8(0); }; let e = element(array_span(t@items), usize(0)); let v = read(e); if (v < len(g)) { unit } else { return u8(0); }; store(element(s, usize(0)), usize(99)); f(t, s, g, n - usize(1)); read(element(g, read(e))) }\n"+use(G%"f(w, array_span(w@items), array_span(dd), usize(2))")),
"alias_count":(0,D+"fn f(t: ref<read,Bag>, c: ref<write,usize>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (read(t@count) < len(g)) { unit } else { return u8(0); }; store(c, usize(99)); f(t, c, g, n - usize(1)); read(element(g, read(t@count))) }\n"+use(G%"f(w, w@count, array_span(dd), usize(2))")),
"alias_count_after_call":(0,D+"fn f(t: ref<read,Bag>, c: ref<write,usize>, g: span<read,u8>, n: usize) -> u8 { if (n == usize(0)) { store(c, usize(99)); return u8(0); } else { unit }; "
 "if (read(t@count) < len(g)) { unit } else { return u8(0); }; f(t, c, g, n - usize(1)); read(element(g, read(t@count))) }\n"+use(G%"f(w, w@count, array_span(dd), usize(2))")),
"no_alias_right":(1,D+"fn f(t: ref<read,Bag>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (read(t@count) < len(g)) { unit } else { return u8(0); }; f(t, g, n - usize(1)); read(element(g, read(t@count))) }\n"+use(G%"let r = f(w, array_span(dd), usize(2)); assert(r == u8(1))")),
"recheck_right":(1,D+"fn f(t: ref<read,Bag>, c: ref<write,usize>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "store(c, usize(1)); f(t, c, g, n - usize(1)); if (read(t@count) < len(g)) { read(element(g, read(t@count))) } else { u8(0) } }\n"+use(G%"let r = f(w, w@count, array_span(dd), usize(2)); assert(r == u8(2))")),
"alias_element":(0,D+"fn f(t: ref<read,Bag>, c: ref<write,usize>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (usize(1) < len(array_span(t@items))) { unit } else { return u8(0); }; let e = element(array_span(t@items), usize(1)); if (read(e) < len(g)) { unit } else { return u8(0); }; store(c, usize(99)); f(t, c, g, n - usize(1)); read(element(g, read(e))) }\n"
  +use("loan_read(d) { |dd| loan_write(b) { |w| if (usize(1) < len(array_span(w@items))) { f(w, element(array_span(w@items), usize(1)), array_span(dd), usize(2)); unit } else { unit } } };")),
"write_through_read":(0,D+"fn f(t: ref<read,Bag>, n: usize) -> u8 { "+H+"store(t@count, usize(1)); f(t, n - usize(1)) }\n"+use(G%"f(w, usize(2))")),
"write_items_through_read":(0,D+"fn f(t: ref<read,Bag>, n: usize) -> u8 { "+H+"if (usize(0) < len(array_span(t@items))) { store(element(array_span(t@items), usize(0)), usize(1)); } else { unit }; f(t, n - usize(1)) }\n"+use(G%"f(w, usize(2))")),
"caller_fact_lost":(0,D+"fn f(t: ref<read,Bag>, c: ref<write,usize>, n: usize) -> u8 { store(c, usize(99)); "+H+" f(t, c, n - usize(1)) }\n"+use(G%"f(w, w@count, usize(2))",post=" let x = loan_read(d) { |dd| read(element(array_span(dd), b@count)) };")),
"caller_fact_kept":(1,D+"fn f(t: ref<read,Bag>, n: usize) -> u8 { "+H+" f(t, n - usize(1)) }\n"+use(G%"f(w, usize(2))",post=" let x = loan_read(d) { |dd| read(element(array_span(dd), b@count)) }; assert(x == u8(1));")),
"length_kept":(1,D+"fn f(t: ref<read,Bag>, s: span<write,usize>, n: usize) -> usize { if (n == usize(0)) { return usize(0); } else { unit }; let k = len(array_span(t@items)); if (usize(2) < k) { store(element(s, usize(0)), usize(5)) } else { unit }; f(t, s, n - usize(1)); if (usize(2) < k) { read(element(array_span(t@items), usize(2))) } else { usize(0) } }\n".replace("store(element(s, usize(0)), usize(5))","if (usize(0) < len(s)) { store(element(s, usize(0)), usize(5)) } else { unit }")+use(G%"f(w, array_span(w@items), usize(2))")),
"nested_owner":(0,D+"struct Outer { bag: Bag, tag: usize }\nfn f(o: ref<read,Outer>, t: ref<read,Bag>, c: ref<write,usize>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (read(o@tag) < len(g)) { unit } else { return u8(0); }; store(c, usize(99)); f(o, t, c, g, n - usize(1)); read(element(g, read(o@tag))) }\nfn main() -> unit { unit }\n"),
"nested_owner_direct":(0,D+"struct Outer { bag: Bag, tag: usize }\nfn f(o: ref<read,Outer>, c: ref<write,usize>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (read(o@tag) < len(g)) { unit } else { return u8(0); }; store(c, usize(99)); f(o, c, g, n - usize(1)); read(element(g, read(o@tag))) }\nfn main() -> unit { unit }\n"),
"node_field":(0,"struct Node { next: usize, value: u32 }\nstruct Net { nodes: HeapArray<Node>, used: usize }\nfn f(o: ref<read,Net>, c: ref<write,usize>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (usize(0) < len(array_span(o@nodes))) { unit } else { return u8(0); }; let e = element(array_span(o@nodes), usize(0)); if (read(e@next) < len(g)) { unit } else { return u8(0); }; store(c, usize(99)); f(o, c, g, n - usize(1)); read(element(g, read(e@next))) }\nfn main() -> unit { unit }\n"),
"whole_node":(0,"struct Node { next: usize, value: u32 }\nstruct Net { nodes: HeapArray<Node>, used: usize }\nfn f(o: ref<read,Net>, c: ref<write,Node>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (usize(0) < len(array_span(o@nodes))) { unit } else { return u8(0); }; let e = element(array_span(o@nodes), usize(0)); if (read(e@next) < len(g)) { unit } else { return u8(0); }; store(c, Node { next: usize(99), value: u32(1) }); f(o, c, g, n - usize(1)); read(element(g, read(e@next))) }\nfn main() -> unit { unit }\n"),
"bare_heap":(0,"fn f(h: ref<read,HeapArray<usize>>, s: span<write,usize>, g: span<read,u8>, n: usize) -> u8 { "+H+
 "if (usize(0) < len(array_span(h))) { unit } else { return u8(0); }; if (usize(0) < len(s)) { unit } else { return u8(0); }; let e = element(array_span(h), usize(0)); if (read(e) < len(g)) { unit } else { return u8(0); }; store(element(s, usize(0)), usize(99)); f(h, s, g, n - usize(1)); read(element(g, read(e))) }\nfn main() -> unit { unit }\n"),
"release_through_read":(0,D+"fn f(t: ref<read,Bag>, n: usize) -> u8 { "+H+"match try_heap_array<usize>(usize(1)) { None => { unit }, Some(h) => { release_heap(replace(t@items, h)) }, }; f(t, n - usize(1)) }\n"+use(G%"f(w, usize(2))")),
"after_release":(0,D+"fn f(t: ref<read,Bag>, n: usize) -> u8 { "+H+"f(t, n - usize(1)) }\nfn main() -> unit { match try_heap_array<usize>(usize(4)) { None => { unit }, Some(h) => { let b = Bag { items: h, count: usize(0) }; loan_read(b) { |w| let Bag { items, count } = b; release_heap(items); f(w, usize(2)); unit }; }, } }\n"),
"exchange_held":(0,D+"fn f(t: ref<read,Bag>, s: span<read,usize>, n: usize) -> u8 { "+H+"f(t, s, n - usize(1)) }\n"+use("loan_write(b) { |w| let s = array_span(w@items); match try_heap_array<usize>(usize(1)) { None => { unit }, Some(h) => { release_heap(replace(w@items, h)); f(w, s, usize(2)); unit }, } };")),
"exchange_not_held":(1,D+"fn f(t: ref<read,Bag>, s: span<read,usize>, n: usize) -> usize { if (n == usize(0)) { len(s) } else { f(t, s, n - usize(1)) } }\n"+use("loan_write(b) { |w| match try_heap_array<usize>(usize(1)) { None => { unit }, Some(h) => { release_heap(replace(w@items, h)); let r = f(w, array_span(w@items), usize(2)); assert(r == usize(1)); unit }, } };")),
"own_bag":(1,D+"fn f(t: ref<read,Bag>, n: usize) -> usize { if (n == usize(0)) { return read(t@count); } else { unit }; match try_heap_array<usize>(n) { None => { usize(0) }, Some(h) => { let b = Bag { items: h, count: n }; let r = loan_read(b) { |w| f(w, n - usize(1)) }; let c = read(t@count); let Bag { items, count } = b; release_heap(items); if (r < usize(100)) { if (c < usize(100)) { r + c } else { r } } else { r } }, } }\n"+use(G%"let r = f(w, usize(3)); assert(r == usize(6))")),
"payload":(0,"struct Box { items: HeapArray<Array<usize,2>>, count: usize }\nfn f(t: ref<read,Box>, c: ref<write,usize>, n: usize) -> u8 { "+H+"store(c, usize(1)); f(t, c, n - usize(1)) }\nfn main() -> unit { unit }\nfn cell(b: ref<read,Box>, r: ref<write,Array<usize,2>>) -> unit { f(b, element(array_span(r), usize(0)), usize(1)); unit }\nfn g(b: ref<write,Box>) -> unit { if (usize(0) < len(array_span(b@items))) { cell(b, element(array_span(b@items), usize(0))) } else { unit } }\n"),
"payload_apart":(1,"struct Box { items: HeapArray<Array<usize,2>>, count: usize }\nfn f(t: ref<read,Box>, c: ref<write,usize>, n: usize) -> u8 { "+H+"store(c, usize(1)); f(t, c, n - usize(1)) }\nfn main() -> unit { unit }\nfn g(b: ref<write,Box>) -> unit { let v = usize(0); loan_write(v) { |x| f(b, x, usize(1)) }; unit }\n"),
"ptr_inside":(0,"struct P { at: ptr<usize>, items: HeapArray<usize> }\nfn f(t: ref<read,P>, n: usize) -> u8 { "+H+"f(t, n - usize(1)) }\nfn main() -> unit { unit }\n"),
"local_kept":(1,D+"fn f(t: ref<read,Bag>, n: usize) -> u8 { "+H+"let b = Array<usize,2>{usize(1),usize(1)}; let k = f(t, n - usize(1)); k }\n"+use(G%"f(w, usize(2))")),
}
def main(k,only=None):
    bad=0
    for n,(ok,t) in CASES.items():
        if only and only not in n: continue
        with tempfile.TemporaryDirectory() as d:
            p=d+'/a.nl'; open(p,'w').write(t); r=subprocess.run([k,'--check',p],capture_output=True,text=True); e=r.stderr.replace(p,'')[:170].split('\n')[0]
            if ok and not r.returncode:
                r=subprocess.run([k,p],capture_output=True,text=True); open(d+'/a.c','w').write(r.stdout)
                if r.returncode: e='EMIT '+r.stderr[:200]
                else:
                    r=subprocess.run(['gcc-14','-std=c17','-Wall','-Wextra','-Werror','-O1','-fsanitize=address,undefined',d+'/a.c','-o',d+'/a'],capture_output=True,text=True); e=r.stderr[:300]
                    if not r.returncode: r=subprocess.run([d+'/a'],capture_output=True,text=True); e=r.stderr[:300]
            good=(r.returncode==0)==bool(ok); bad+=not good
            print('  ' if good else '!!',n,r.returncode,e)
    print('bad',bad)
if __name__=='__main__': main(*sys.argv[1:])
