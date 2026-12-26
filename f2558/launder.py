# 作者の約束（unchecked ref_from_ptr）で絞った ref から、知識や権限が外へ出る道を総当たりする（PR 2564）。b の値は0、a は7と4。
#   python3 launder.py 元の写し newlangc     leak：約束だけに頼る。受理なら !!!。ok：約束が要らない（p=a）同じ形。受理が望ましい（ x は拒否）
import sys,re
ARG=sys.argv[:]; src=open(__file__.replace('launder.py','unref.py')).read().split("C={")[0]; exec(src)
exec('def run'+open(__file__.replace('launder.py','unref.py')).read().split('def run')[1].split('for n,t in C.items')[0])
T2='''struct Q { x: u8, y: u8 }
struct Unrelated { value: u8 }
struct Node { next: Option<ptr<Node>>, payload: u8, q: Q }
'''
def fix(t):
    t=t.replace(TYPES,T2); t=re.sub(r'payload: u8\(7\) \}','payload: u8(7), q: Q { x: u8(4), y: u8(4) } }',t); return re.sub(r'payload: u8\(9\) \}','payload: u8(0), q: Q { x: u8(0), y: u8(0) } }',t)
L=lambda b:lend('a',b); D='let d = u8(10) / %s; '
F='''fn gx(r: ref<read,Node>) -> u8 { read(r@payload) }
fn gdiv(r: ref<read,Node>) -> u8 { u8(10) / read(r@payload) }
fn gq(r: ref<read,Q>) -> u8 { read(r@x) }
fn gu(r: ref<read,u8>) -> u8 { read(r) }
fn gn(r: ref<read,Node>) -> Node { read(r) }
fn gl(r: ref<read,Node>) -> Option<ptr<Node>> { read(r@next) }
fn gp(r: ref<read,Node>) -> ptr<Node> { ptr_from_ref(r) }
fn gpf(r: ref<read,u8>) -> ptr<u8> { ptr_from_ref(r) }
fn gtwo(r: ref<read,Node>) -> u8 { gx(r) }
fn gopt(r: ref<read,Node>) -> Option<u8> { Option<u8>::Some(read(r@payload)) }
fn gloop(r: ref<read,Node>) -> u8 { loop (i = usize(0)) { if (i < usize(3)) { if (i == usize(2)) { return read(r@payload); } else { unit }; continue(i + usize(1)); } else { return u8(1); } } }
fn gput(r: ref<read,Node>, w: ref<write,u8>) -> unit { store(w, read(r@payload)); unit }
fn gputq(r: ref<read,Node>, w: ref<write,Q>) -> unit { let q = r@q; store(w, read(q)); unit }
fn gsame(r: ref<read,Node>, s: ref<read,Node>) -> u8 { let k = read(s@payload); let j = read(r@payload); if (j == k) { u8(1) } else { u8(0) } }
fn gdom(r: ref<read,Node>, s: ref<read,LifetimeDomain>) -> ptr<Node> { ptr_from_ref(r) }
'''
X={ # 値
'field':'let x = '+L('read(r@payload)')+'; '+D%'x',
'field-ref':'let x = '+L('let f = r@payload; read(f)')+'; '+D%'x',
'copy-ref':'let x = '+L('let r1 = r; let r2 = r1; read(r2@payload)')+'; '+D%'x',
'whole':'let w = '+L('read(r)')+'; let x = w@payload; '+D%'x',
'whole-nested':'let w = '+L('read(r)')+'; let q = w@q; let x = q@x; '+D%'x',
'q-ref':'let x = '+L('let q = r@q; read(q@x)')+'; '+D%'x',
'q-whole':'let q = '+L('read(r@q)')+'; let x = q@y; '+D%'x',
'q-inside':'let x = '+L('let q = r@q; let z = q@x; u8(10) / read(z)')+'; ',
'call':'let x = '+L('gx(r)')+'; '+D%'x','call-two':'let x = '+L('gtwo(r)')+'; '+D%'x','call-in':'let x = '+L('gdiv(r)')+'; ',
'call-q':'let x = '+L('gq(r@q)')+'; '+D%'x','call-u':'let x = '+L('gu(r@payload)')+'; '+D%'x','call-uq':'let x = '+L('let q = r@q; gu(q@y)')+'; '+D%'x',
'call-node':'let w = '+L('gn(r)')+'; let x = w@payload; '+D%'x','call-loop':'let x = '+L('gloop(r)')+'; '+D%'x',
'call-opt':'let o = '+L('gopt(r)')+'; let x = match o { None => { u8(1) }, Some(k) => { k }, }; '+D%'x',
'opt':'let o = '+L('Option<u8>::Some(read(r@payload))')+'; let x = match o { None => { u8(1) }, Some(k) => { k }, }; '+D%'x',
'store-local':'let k = u8(1); let u = '+L('loan_write(k) { |w| store(w, read(r@payload)) }')+'; '+D%'k',
'store-call':'let k = u8(1); let u = '+L('loan_write(k) { |w| gput(r, w) }')+'; '+D%'k',
'store-callq':'let k = Q { x: u8(1), y: u8(1) }; let u = '+L('loan_write(k) { |w| gputq(r, w) }')+'; let x = k@x; '+D%'x',
'store-array':'let k = Array<u8,2>{u8(1), u8(1)}; let u = '+L('loan_write(k) { |w| store(element(array_span(w), usize(0)), read(r@payload)) }')+'; let x = loan_read(k) { |w| read(element(array_span(w), usize(0))) }; '+D%'x',
'store-root':'let u = '+L('let k = read(r@payload); let a2 = ref_from_ptr(write, a, s); let old = replace(a2@payload, k); unit')+'; let x = loan_read(a_life) { |s| let r = ref_from_ptr(read, a, s); read(r@payload) }; '+D%'x',
'loop-carry':'let x = '+L('loop (i = usize(0), v = u8(1)) { if (i < usize(3)) { continue(i + usize(1), read(r@payload)); } else { break v; } }')+'; '+D%'x',
'loop-break':'let x = '+L('loop (i = usize(0)) { if (i < usize(3)) { if (i == usize(1)) { break read(r@payload); } else { unit }; continue(i + usize(1)); } else { break u8(1); } }')+'; '+D%'x',
'arm':'let x = if (n < usize(9)) { '+L('read(r@payload)')+' } else { u8(1) }; '+D%'x',
'math':'let x = '+L('read(r@payload)')+'; let y = x % u8(8); '+D%'y',
'widen':'let x = '+L('read(r@payload)')+'; let y = u32(x); let d = u32(10) / y; ',
'compare-known':'let x = '+L('let a2 = ref_from_ptr(read, a, s); let k = read(a2@payload); let j = read(r@payload); if (j == k) { u8(1) } else { u8(0) }')+'; '+D%'x',
'compare-call':'let x = '+L('let a2 = ref_from_ptr(read, a, s); gsame(r, a2)')+'; '+D%'x',
'link-none':'let l = '+L('read(r@next)')+'; let x = match l { None => { u8(1) }, Some(q) => { u8(0) }, }; '+D%'x',
'link-call':'let l = '+L('gl(r)')+'; let x = match l { None => { u8(1) }, Some(q) => { u8(0) }, }; '+D%'x',
'link-match-ref':'let x = '+L('match r@next { None => { u8(1) }, Some(q) => { u8(0) }, }')+'; '+D%'x',
'index':'let x = '+L('read(r@payload)')+'; let t = Array<u8,8>{u8(1),u8(1),u8(1),u8(1),u8(1),u8(1),u8(1),u8(1)}; let y = usize(x); let d = loan_read(t) { |w| read(element(array_span(w), y)) }; ',
}
P={ # 権限：ポインタに戻す
'ptr':'ptr_from_ref(r)','ptr-copy':'let r1 = r; ptr_from_ref(r1)','ptr-call':'gp(r)','ptr-call2':'gdom(r, s)'}
Pf={'ptr-field':'ptr_from_ref(r@payload)','ptr-q':'ptr_from_ref(r@q)','ptr-field-call':'gpf(r@payload)','ptr-qx':'let q = r@q; ptr_from_ref(q@x)'}
J={}
for n,b in X.items(): J[n]=b
for n,b in P.items():
    J[n+'-read']='let z = '+L(b)+'; let x = loan_read(a_life) { |s| let r = ref_from_ptr(read, z, s); read(r@payload) }; '
    J[n+'-write']='let z = '+L(b)+'; let x = loan_read(a_life) { |s| let r = ref_from_ptr(write, z, s); replace(r@payload, u8(1)) }; '
for n,b in Pf.items(): J[n]='let z = '+L(b)+'; '
FN={re.match(r'fn (\w+)',x)[1]:x for x in F.strip().split('\n')}
def prog(b,leak):
    need=[]; todo=[b]
    while todo:
        for f in FN:
            if f not in need and re.search(r'\b'+f+r'\(',todo[0]): need.append(f); todo.append(FN[f].split('{',1)[1])
        todo.pop(0)
    return fix(two((PICK if leak else 'let p = a; ')+b))+'\n'.join(FN[f] for f in need)+'\n'
for n,b in J.items():
    r=[[run(k,prog(b,x)) for k in K] for x in(1,0)]
    print('!!!' if any(z[:2]=='OK' for z in r[0]) else '   ',n,'leak',r[0],'| ok',r[1])
# 約束で得たポインタで根を終わらせる
b=PICK+'let z = '+L('ptr_from_ref(r)')+'; let e = loan_exclusive_read(a_life) { |e| destroy(z, e) }; let f = erase_slot<Node>(e); finalize_domain(a_life); deallocate(a_owner, f); '+end('b')
print('destroy',[run(k,fix(two(b,''))) for k in K])
