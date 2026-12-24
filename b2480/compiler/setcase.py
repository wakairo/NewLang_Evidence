"""Set cases for the compiler copy (run-time sized set, temporary unchecked release).
usage: setcase.py NEWLANGC OUTDIR ; accepted programs run under ASan/UBSan."""
import subprocess,sys,os,re,concurrent.futures as cf
NC,OUT=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True)
HOST='#include <stdio.h>\n#include <stdint.h>\nuint32_t nl_b2480_in(void){static uint32_t n; return n<3?++n:0;}\nvoid nl_b2480_out(uint32_t v){printf("%u\\n",v);}\n'
P='''struct Node { next: Option<ptr<Node>>, v: u32 }
fn end(p: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit { b2480_release(p, s); }
fn cut(p: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit { let w = ref_from_ptr(write, p, s); store(w@next, Option<ptr<Node>>::None); }
fn link(p: ptr<Node>, q: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit { let w = ref_from_ptr(write, p, s); store(w@next, Option<ptr<Node>>::Some(q)); }
fn show(p: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit { let r = ref_from_ptr(read, p, s); let v = read(r@v); b2480_out(v); }
fn nxt(p: ptr<Node>, s: ref<read, LifetimeDomain>) -> Option<ptr<Node>> { let r = ref_from_ptr(read, p, s); let n = read(r@next); n }
struct Two { x: Option<ptr<Node>>, y: Option<ptr<Node>> }
fn twice(p: ptr<Node>, s: ref<read, LifetimeDomain>) -> Two { Two { x: Option<ptr<Node>>::Some(p), y: Option<ptr<Node>>::Some(p) } }
fn main() -> unit { let life = lifetime_domain(); let other = lifetime_domain();
 loan_read(life) { |s| loan_read(other) { |t|
  match b2480_add(Node { next: Option<ptr<Node>>::None, v: u32(1) }, s) { None => { unit }, Some(a) => {
   match b2480_add(Node { next: Option<ptr<Node>>::None, v: u32(2) }, %s) { None => { unit }, Some(b) => {
%s
   unit } } } } } };
 finalize_domain(life); finalize_domain(other); }
'''
NONE='Option<ptr<Node>>::None'; SOME='Option<ptr<Node>>::Some'
C=[]
def c(n,e,body,B='s'): C.append((n,e,P%(B,body)))
c('new_apart','+','end(b, s); show(a, s); end(a, s);')                       # rows 9, 11
c('new_apart2','+','end(a, s); show(b, s); end(b, s);')
c('double_end','-','end(b, s); end(b, s); end(a, s);')
c('use_after','-','end(b, s); show(b, s); end(a, s);')
c('ce1_copy_over_call','-','let y = b; end(b, s); show(y, s); end(a, s);')
c('ce2_other_set','-','link(a, b, s);','t')
c('ce2b_add_other','-',f'match b2480_add(Node {{ next: {SOME}(b), v: u32(3) }}, s) {{ None => {{ unit }}, Some(q) => {{ unit }} }};','t')
c('other_set_survives','+','end(b, t); show(a, s); end(a, s);','t')
c('release_wrong_set','-','end(b, s);','t')
c('read_wrong_set','-','show(b, s);','t')
c('link_read_after_end','-','link(a, b, s); let q = nxt(a, s); cut(a, s); end(b, s); match q { None => { unit }, Some(p) => { show(p, s); } };')
c('match_after_end','-','link(a, b, s); let q = nxt(a, s); match q { None => { unit }, Some(p) => { cut(a, s); end(b, s); show(p, s); } };')
c('link_read_compared','+','let q = nxt(a, s); match q { None => { unit }, Some(p) => { if (b2480_same(p, b)) { unit } else { end(b, s); show(p, s); } } };')
c('compared_true_edge','-','link(a, b, s); let q = nxt(a, s); match q { None => { unit }, Some(p) => { if (b2480_same(p, b)) { cut(a, s); end(b, s); show(p, s); } else { unit } } };')
c('compared_after_if','-','link(a, b, s); let q = nxt(a, s); match q { None => { unit }, Some(p) => { if (b2480_same(p, b)) { unit } else { unit }; cut(a, s); end(b, s); show(p, s); } };')
c('ce6_stale_false','-','link(a, b, s); let x = b; cut(a, s); let c1 = b2480_same(a, x); end(b, s); if (c1) { unit } else { show(x, s); };')
c('ce7_loop_untold','-','link(a, b, s); let y = b; loop (i = u32(0)) { let q = nxt(a, s); match q { None => { break unit; }, Some(p) => { cut(a, s); if (b2480_same(p, a)) { break unit; } else { end(p, s); continue(i); } } } }; show(y, s); end(a, s);')
c('ce7_loop_ok','+','link(a, b, s); loop (i = u32(0)) { let q = nxt(a, s); match q { None => { break unit; }, Some(p) => { cut(a, s); if (b2480_same(p, a)) { break unit; } else { end(p, s); continue(i); } } } }; show(a, s); end(a, s);')
c('one_edge_ends','-','let k = b2480_in(); if (k == u32(1)) { end(b, s); } else { unit }; show(b, s);')
c('one_arm_ends','-','let q = nxt(a, s); match q { None => { end(b, s); }, Some(p) => { unit } }; show(b, s);')
c('continue_ends','-','loop (i = b2480_in()) { show(b, s); if (i == u32(1)) { end(b, s); continue(b2480_in()); } else { break unit; } }; end(a, s);')
c('continue_ends_param','-',f'loop (i = b2480_in(), q = {SOME}(b)) {{ match q {{ None => {{ break unit; }}, Some(p) => {{ show(p, s); if (i == u32(1)) {{ if (b2480_same(p, a)) {{ break unit; }} else {{ end(p, s); continue(b2480_in(), q); }} }} else {{ break unit; }} }} }} }}; end(a, s);')
c('break_ends','-','loop (i = b2480_in()) { if (i == u32(1)) { end(b, s); break unit; } else { break unit; } }; show(b, s);')
c('ce10_two_results','-','let r = twice(b, s); let x = r@x; let y = r@y; match x { None => { unit }, Some(p) => { match y { None => { unit }, Some(q) => { end(p, s); show(q, s); } } } };')
c('ce10b_two_apart','-',f'let r = twice(b, s); let x = r@x; let y = r@y; match x {{ None => {{ unit }}, Some(p) => {{ end(p, s); match y {{ None => {{ unit }}, Some(q) => {{ show(q, s); }} }} }} }};')
c('ce11_same_at_head','-',f'loop (p = {SOME}(b), q = {SOME}(b), i = b2480_in()) {{ match p {{ None => {{ break unit; }}, Some(x) => {{ match q {{ None => {{ break unit; }}, Some(y) => {{ end(x, s); show(y, s); break unit; }} }} }} }} }};')
c('head_apart_lost','-',f'loop (p = {SOME}(a), q = {SOME}(b), i = b2480_in()) {{ match p {{ None => {{ break unit; }}, Some(x) => {{ match q {{ None => {{ break unit; }}, Some(y) => {{ if (i == u32(1)) {{ continue({SOME}(b), {SOME}(b), b2480_in()); }} else {{ end(x, s); show(y, s); break unit; }} }} }} }} }} }};')
c('alias_write_seen','+','link(a, b, s); link(b, a, s); let q = nxt(a, s); match q { None => { unit }, Some(p) => { let w = ref_from_ptr(write, p, s); let r = ref_from_ptr(read, b, s); store(w@v, u32(9)); let v = read(r@v); b2480_out(v); assert(v == u32(9)); } }; cut(b, s); end(b, s); end(a, s);')
c('alias_write_stale_link','-','link(a, b, s); let r = ref_from_ptr(read, a, s); let q = read(r@next); let w = ref_from_ptr(write, a, s); store(w@next, '+NONE+'); end(b, s); match q { None => { unit }, Some(p) => { show(p, s); } };')
c('ref_over_end','-','let r = ref_from_ptr(read, b, s); end(b, s); let v = read(r@v); b2480_out(v); end(a, s);')
c('ref_apart_over_end','+','let r = ref_from_ptr(read, a, s); end(b, s); let v = read(r@v); b2480_out(v); end(a, s);')
c('store_dead_link','-','end(b, s); link(a, b, s); end(a, s);')
c('add_dead_link','-',f'end(b, s); match b2480_add(Node {{ next: {SOME}(b), v: u32(3) }}, s) {{ None => {{ unit }}, Some(q) => {{ unit }} }};')
c('add_then_ends','+',f'match b2480_add(Node {{ next: {SOME}(b), v: u32(3) }}, s) {{ None => {{ unit }}, Some(q) => {{ show(q, s); end(q, s); }} }}; end(b, s); end(a, s);')
c('new_vs_older_link','+',f'link(a, b, s); let o = nxt(a, s); match b2480_add(Node {{ next: {NONE}, v: u32(3) }}, s) {{ None => {{ unit }}, Some(q) => {{ end(q, s); match o {{ None => {{ unit }}, Some(p) => {{ show(p, s); }} }} }} }};')
c('reused_address','-',f'let y = b; end(b, s); match b2480_add(Node {{ next: {NONE}, v: u32(3) }}, s) {{ None => {{ unit }}, Some(q) => {{ show(y, s); }} }};')
c('ce9_loan_write','-',"let var_ = b; let u = loan_write(var_) { |h| store(h, a); unit }; end(a, s); show(var_, s);")
fin='match best { None => { unit }, Some(b2) => { show(b2, s); } };'
c('best_simple','+','link(a, b, s); let best = loop (c = Option<ptr<Node>>::Some(a), best = Option<ptr<Node>>::None) { match c { None => { break best; }, Some(p) => { let n = nxt(p, s); continue(n, Option<ptr<Node>>::Some(p)); } } }; '+fin)
c('best_keep','+','link(a, b, s); let best = loop (c = Option<ptr<Node>>::Some(a), best = Option<ptr<Node>>::None) { match c { None => { break best; }, Some(p) => { let n = nxt(p, s); match best { None => { continue(n, Option<ptr<Node>>::Some(p)); }, Some(z) => { continue(n, best); } } } } }; '+fin)
c('best_keep2','+','link(a, b, s); let best = loop (c = Option<ptr<Node>>::Some(a), best = Option<ptr<Node>>::Some(a)) { match c { None => { break best; }, Some(p) => { let n = nxt(p, s); match best { None => { continue(n, Option<ptr<Node>>::Some(p)); }, Some(z) => { continue(n, best); } } } } }; '+fin)
c('best_keep3','+','link(a, b, s); let best = loop (c = Option<ptr<Node>>::Some(a), best = Option<ptr<Node>>::None) { match c { None => { break best; }, Some(p) => { let n = nxt(p, s); match best { None => { continue(n, Option<ptr<Node>>::Some(p)); }, Some(z) => { continue(n, Option<ptr<Node>>::Some(z)); } } } } }; '+fin)
c('unentered_end','-','loop (best = Option<ptr<Node>>::None, i = b2480_in()) { match best { None => { continue(Option<ptr<Node>>::Some(b), b2480_in()); }, Some(z) => { show(z, s); if (b2480_same(z, a)) { break unit; } else { end(z, s); if (i == u32(2)) { continue(best, b2480_in()); } else { break unit; } } } } };')
c('unentered_end_outer','-','loop (best = Option<ptr<Node>>::None, i = b2480_in()) { show(b, s); match best { None => { continue(Option<ptr<Node>>::Some(b), b2480_in()); }, Some(z) => { end(z, s); if (i == u32(2)) { continue(Option<ptr<Node>>::None, b2480_in()); } else { break unit; } } } };')
c('unentered_other_set','-','loop (best = Option<ptr<Node>>::None, i = b2480_in()) { match best { None => { continue(Option<ptr<Node>>::Some(b), b2480_in()); }, Some(z) => { show(z, s); break unit; } } };','t')
c('best_after_end','-','link(a, b, s); let best = loop (c = Option<ptr<Node>>::Some(a), best = Option<ptr<Node>>::None) { match c { None => { break best; }, Some(p) => { let n = nxt(p, s); continue(n, Option<ptr<Node>>::Some(p)); } } }; cut(a, s); end(b, s); '+fin)
c('outer_lost_in_two_passes','-','loop (i = b2480_in(), q = Option<ptr<Node>>::Some(a)) { match q { None => { break unit; }, Some(p) => { show(b, s); if (b2480_same(p, a)) { continue(b2480_in(), Option<ptr<Node>>::Some(b)); } else { end(p, s); continue(b2480_in(), Option<ptr<Node>>::Some(a)); } } } };')
c('alias_none_believed','-','let k = b2480_in(); if (k == u32(9)) { link(a, b, s); } else { link(a, a, s); }; let q = nxt(a, s); match q { None => { unit }, Some(p) => { let w = ref_from_ptr(write, a, s); let z = ref_from_ptr(write, p, s); store(w@next, Option<ptr<Node>>::None); store(z@next, Option<ptr<Node>>::Some(b)); let n = read(w@next); store(w@next, Option<ptr<Node>>::None); end(b, s); match n { None => { unit }, Some(x) => { show(x, s); } }; } };')
c('join_two_sets','-','loop (q = Option<ptr<Node>>::Some(a), i = b2480_in()) { match q { None => { break unit; }, Some(z) => { if (i == u32(9)) { continue(Option<ptr<Node>>::Some(b), b2480_in()); } else { end(a, s); show(z, t); break unit; } } } };','t')
c('head_dead_edge','-','loop (q = Option<ptr<Node>>::Some(a), i = b2480_in()) { match q { None => { break unit; }, Some(z) => { show(z, s); if (i == u32(1)) { match b2480_add(Node { next: Option<ptr<Node>>::None, v: u32(3) }, s) { None => { break unit; }, Some(d) => { end(d, s); continue(Option<ptr<Node>>::Some(d), b2480_in()); } } } else { break unit; } } } };')
c('alias_scalar','-','let k = b2480_in(); if (k == u32(9)) { link(a, b, s); } else { link(a, a, s); }; let q = nxt(a, s); match q { None => { unit }, Some(p) => { let w = ref_from_ptr(write, a, s); let z = ref_from_ptr(write, p, s); store(w@v, u32(1)); store(z@v, u32(0)); let n = read(w@v); let d = u32(6) / n; b2480_out(d); } };')
c('ce4_exchange','-','loop (x = s, y = t, i = b2480_in()) { show(a, x); if (i == u32(1)) { continue(y, x, b2480_in()); } else { break unit; } };')
c('ce3_field_release','-','let r = ref_from_ptr(read, b, s); let f = ptr_from_ref(r@v); b2480_release(f, s);')
c('ce3_field_stale','-','let r = ref_from_ptr(read, b, s); let f = ptr_from_ref(r@v); end(b, s); let g = ref_from_ptr(read, f, s); let v = read(g); b2480_out(v);')
def one(x):
    k,e,src=x; f=f'{OUT}/{k}.nl'; open(f,'w').write(src)
    r=subprocess.run([NC,'--check',f],capture_output=True,text=True)
    if r.returncode: v='reject '+(re.search(r'\[(.*?)\]: (.*)',r.stderr+r.stdout) or [0,'?'+r.stderr[:80],''])[1]
    else:
        g=f'{OUT}/{k}.c'; r=subprocess.run([NC,'--emit-c17-to',os.path.abspath(g),f],capture_output=True,text=True)
        if r.returncode: v='ACCEPT but no C17: '+r.stderr.strip()[:80]
        else:
            open(f'{OUT}/{k}.h.c','w').write(HOST)
            q=subprocess.run(['gcc-14','-std=c17','-O0','-g','-w','-fsanitize=address,undefined',g,f'{OUT}/{k}.h.c','-o',f'{OUT}/{k}.x'],capture_output=True,text=True)
            y=subprocess.run([f'{OUT}/{k}.x'],capture_output=True,text=True,timeout=10,env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0')) if not q.returncode else q
            m=re.search(r'ERROR: AddressSanitizer: \S+',y.stderr); v=f'ACCEPT run={y.returncode} '+(m.group(0)[7:] if m else y.stderr.strip()[:80])
    ok = e=='?' or (e=='-' and v.startswith('reject')) or (e=='+' and v.startswith('ACCEPT run=0'))
    return ok,k,e,v
bad=0
with cf.ThreadPoolExecutor(3) as ex:
    for ok,k,e,v in ex.map(one,C):
        bad+=not ok; print(('ok ' if ok else 'BAD'),e,f'{k:22}',v)
print('bad',bad)
