"""V's official faults for the direct form (v2480/pank/uncounted_faults.py at a4be63984c54), and changes 1 and 3, in the copy's syntax.
usage: vfaults.py NEWLANGC V2480 S3.nl"""
import sys,json,tempfile,concurrent.futures as cf,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import s3run as R
nc,V,nl=sys.argv[1:4]; S=open(nl).read()
def f(*ps,src=S):
    for a,b in ps: assert src.count(a)==1,(src.count(a),a); src=src.replace(a,b)
    return src
O='Option<ptr<Node>>'
PV=f'  match p {{ None => {{ unit }}, Some(q) => {{ let w = ref_from_ptr(write, q, s); store(w@next, n); }} }};\n'
NX=f'  match n {{ None => {{ unit }}, Some(q) => {{ let w = ref_from_ptr(write, q, s); store(w@prev, p); }} }};\n'
def only(m,fld,put,val,when): # V's S2..S4: the neighbour is written only when (when=Some) / unless it is the sentinel
    w=f'{{ let w = ref_from_ptr(write, q, s); store(w@{put}, {val}); }}'
    a,b=(('{ unit }',w) if when else (w,'{ unit }'))
    return f'  match {m} {{ None => {{ unit }}, Some(q) => {{ let g = ref_from_ptr(read, q, s); let e = read(g@{fld}); match e {{ None => {a}, Some(z) => {b} }}; }} }};\n'
REL='  b2480_release(x, s);\n'
A0='None => { u32(0) },\n    Some(e) =>'
CL='let ok = list_remove(head, tail, x, s); if (ok == u32(1)) { continue(ok); } else { break unit; }'
DEL='Some(p) => { let ok = list_remove(head, tail, p, s); b2480_out(ok); }'
ALL='let ok = list_remove(head, tail, x, s);\n          if (n < u32(1000000000)) { continue(nx, n + u32(1)); }'
END='  list_clear(head, tail, s);\n}\nfn main'
APP='let ok = list_append(tail, k, s); b2480_out(u32(1097)); b2480_out(ok); b2480_out(u32(1010));'
i=S.index('fn list_clear('); j=S.index('fn print_list(')
U4=S[:i]+f'''fn list_clear(head: ptr<Node>, tail: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit {{
  let r = ref_from_ptr(read, head, s); let first = read(r@next);
  loop (cur = first) {{ match cur {{ None => {{ break unit; }}, Some(x) => {{
    if (b2480_same(x, head)) {{ break unit; }} else {{ if (b2480_same(x, tail)) {{ break unit; }} else {{
      let rx = ref_from_ptr(read, x, s); let nx = read(rx@next);
      if (b2480_same(nx, x)) {{ break unit; }} else {{ b2480_release(x, s); continue(nx); }} }} }} }} }} }}
}}
'''+S[j:]
F={
'A1':f((A0,f'None => {{ let o = b2480_add(Node {{ next: {O}::None, prev: {O}::None, key: key }}, s); u32(0) }},\n    Some(e) =>')),
'A2':f((APP,APP+' if (ok == u32(0)) { break unit; } else { unit };'),(END,'}\nfn main'),('if (op == u32(0)) { break unit; }','if (op == u32(0)) { list_clear(head, tail, s); break unit; }')),
'A3':f((A0,f'None => {{ let wp = ref_from_ptr(write, p, s); store(wp@next, {O}::None); u32(0) }},\n    Some(e) =>')),
'D1':f((REL,REL+REL)),
'D2':f((DEL,DEL.replace('b2480_out(ok);','let o2 = list_remove(head, tail, p, s); b2480_out(ok);'))),
'L1':f((REL,'')),
'L2':f((END,'}\nfn main')),
'L3':f((CL,CL.replace('continue(ok);','break unit;'))),
'S1':f((PV,''),(NX,'')),
'S2':f((NX,only('n','next','prev','p',False))),
'S3':f((PV,only('p','prev','next','n',True))),
'S4':f((NX,only('n','next','prev','p',True))),
'U1':f((ALL,ALL.replace('if (n <','let ry = ref_from_ptr(read, x, s); let ny = read(ry@next);\n          if (n <').replace('continue(nx,','continue(ny,'))),
'U2':f((CL,CL.replace('continue(ok);','let ry = ref_from_ptr(read, x, s); let ny = read(ry@next); continue(ok);'))),
'U3':f((DEL,DEL.replace('b2480_out(ok);','let ry = ref_from_ptr(read, p, s); let k2 = read(ry@key); b2480_out(k2);'))),
'U4':U4,
'W1':f((REL,'  match n { None => { b2480_release(x, s); }, Some(q) => { b2480_release(q, s); } };\n')),
'G1':f(('if (k == key) { break Option<ptr<Node>>::Some(p); } else { continue(n); }','if (k < key) { continue(n); } else { break Option<ptr<Node>>::Some(p); }')),
}
CH1='''fn remove_largest(head: ptr<Node>, tail: ptr<Node>, s: ref<read, LifetimeDomain>) -> u32 {
  let r = ref_from_ptr(read, head, s); let first = read(r@next);
  let best = loop (c = first, best = Option<ptr<Node>>::None, m = u32(0)) { match c { None => { break best; }, Some(p) => {
    if (b2480_same(p, tail)) { break best; } else {
      let q = ref_from_ptr(read, p, s); let k = read(q@key); let n = read(q@next);
      match best { None => { continue(n, Option<ptr<Node>>::Some(p), k); }, Some(b) => { if (m < k) { continue(n, Option<ptr<Node>>::Some(p), k); } else { continue(n, best, m); } } } } } } };
  match best { None => { u32(1999) }, Some(b) => { let q = ref_from_ptr(read, b, s); let k = read(q@key); let ok = list_remove(head, tail, b, s); k } }
}
'''
def ch(lib,op): return f(('fn serve(',lib+'fn serve('),('    if (op == u32(99)) {',op+'    if (op == u32(99)) {'),(' else { unit } } } } };',' else { unit } } } } } };'))
G={'change1':ch(CH1,'    if (op == u32(103)) { let k = remove_largest(head, tail, s); b2480_out(u32(1103)); b2480_out(k); b2480_out(u32(1010)); } else {\n'),
'change3':ch('','''    if (op == u32(105)) { let k = b2480_in(); let j = b2480_in(); let f = list_find(head, tail, k, s); b2480_out(u32(1105));
      match f { None => { b2480_out(u32(0)); }, Some(p) => { let ok = insert_after(p, j, s); b2480_out(ok); } }; b2480_out(u32(1010)); } else {\n''')}
import subprocess
def one(x):
    k,src=x; kind=k if k in G else 'core'
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.nl','w').write(src)
        c=subprocess.run([nc,'--check',d+'/x.nl'],capture_output=True,text=True)
        if c.returncode: return f'{k:8} static: '+c.stderr.strip().split(': ',1)[1].splitlines()[0][:110]
        e=R.emit(nc,d+'/x.nl',d)
        if e: return f'{k:8} ACCEPTED, no C17: {e}'
        cs=[json.loads(l) for l in open(f'{V}/cases-{kind}.jsonl')]; cs=[c for c in cs if c['name']!='many' or kind!='core' or k in G]
        return f'{k:8} accepted; ASan {len(cs)}: {R.run(d,cs,"ASAN",2)[0]}'
with cf.ThreadPoolExecutor(2) as ex:
    n=0
    for r in ex.map(one,[*G.items(),*F.items()]): print(r,flush=True)
