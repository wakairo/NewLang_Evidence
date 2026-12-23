import subprocess,sys
exec(open('/tmp/w/q/pre.py').read().split("P={}")[0])
H={'retire':("fn retire(p: ptr<Node>, a: Allocation, d: LifetimeDomain) -> unit { let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let m = erase_slot<Node>(e); finalize_domain(d); deallocate(a, m); unit }\n","retire(p0, a0, d);",[],False),
'get':("fn get(p: ptr<Node>, d: ref<read, LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, d); read(r@payload) }\n","let v = loan_read(d) { |s| get(p0, s) };",[0],True),
'setl':("fn setl(r: ref<write, Node>, p: ptr<Node>) -> unit { store(r@next, Option<ptr<Node>>::Some(p)); unit }\n","loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); setl(r, p0) };",[0],True),
'field':("fn sf(r: ref<write, Option<ptr<Node>>>) -> unit { store(r, Option<ptr<Node>>::None); unit }\n","loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); sf(r@next) };",[0],True),
'fieldv':("fn sf(r: ref<write, u8>) -> unit { store(r, u8(4)); unit }\n","loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); sf(r@payload) };",[0],True),
'fieldr':("fn sf(r: ref<read, u8>) -> u8 { read(r) }\n","let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); sf(r@payload) };",[0],True),
'retn':("fn sf(r: ref<read, Node>) -> Option<ptr<Node>> { read(r@next) }\n","let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); sf(r) };",[0],True),
'retnode':("fn sf(r: ref<read, Node>) -> Node { read(r) }\n","let v = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); sf(r) };",[0],True),
'mk':("fn sf(n: Option<ptr<Node>>, v: u8) -> Node { Node { next: n, payload: v } }\n","let v = sf(Option<ptr<Node>>::Some(p0), u8(3)); loan_read(d) { |s| let r = ref_from_ptr(write, p0, s); store(r, v) };",[0],True),
'dom':("fn fin(d: LifetimeDomain) -> unit { finalize_domain(d); unit }\n","let e = loan_exclusive_read(d) { |z| destroy(p0, z) }; let m = erase_slot<Node>(e); deallocate(a0, m); fin(d);",[],False),
'alloc':("fn fr(a: Allocation, m: Storage) -> unit { deallocate(a, m); unit }\n","let e = loan_exclusive_read(d) { |z| destroy(p0, z) }; let m = erase_slot<Node>(e); fr(a0, m); finalize_domain(d);",[],False),
'swap':("fn sw(a: ref<write, Node>, b: ref<write, Node>) -> unit { let t = read(a@next); store(a@next, read(b@next)); store(b@next, t); unit }\n",None,None,None)}
S={'legacy':"struct Node { next: Option<ptr<Node>>, payload: u8 }\n",'moved':"struct Node { payload: u8, next: Option<ptr<Node>> }\n",'plain':"struct Node { next: u8, payload: u8 }\n"}
for k,(f,b,fr,fi) in H.items():
  if b is None: continue
  for s,d in S.items():
    src=nodes(1,b,decl=d,init=lambda i:"next: "+("u8(0)" if s=='plain' else "Option<ptr<Node>>::None")+", payload: u8(1)",fns=f,free=fr,fin=fi)
    if s=='plain': 
      if 'Option' in f+b: continue
    open('h.nl','w').write(src); o=[]
    for nl in ('/tmp/w/n0','/tmp/w/n1'):
      p=subprocess.run([nl,'h.nl'],capture_output=True,text=True); o.append('ok' if not p.returncode else p.stderr[p.stderr.index('['):p.stderr.index(']')+1])
    print(k,s,*o)
