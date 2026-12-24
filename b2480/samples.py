LIST = '''
struct Node { value: u32, prev: link<Node>, next: link<Node> }
struct List { first: link<Node>, last: link<Node> }
fn push_back(D: domain, l: ptr<List>@D, v: u32) -> (u32) {
  alloc Node as g {
    let p = init(g, D, v, l.last, none<Node>@D);
    match l.last { none { l.first = some(p); } some(t) { t.next = some(p); } }
    l.last = some(p);
    return 1;
  } else { return 0; }
}
fn push_front(D: domain, l: ptr<List>@D, v: u32) -> (u32) {
  alloc Node as g {
    let p = init(g, D, v, none<Node>@D, l.first);
    match l.first { none { l.last = some(p); } some(t) { t.prev = some(p); } }
    l.first = some(p);
    return 1;
  } else { return 0; }
}
// O(1); returns the following node. The else arm is "still referenced".
fn remove(D: domain, l: ptr<List>@D, p: ptr<Node>@D) -> (opt<Node>@D, u32) {
  match p.prev { none { l.first = p.next; } some(a) { a.next = p.next; } }
  match p.next { none { l.last = p.prev; } some(b) { b.prev = p.prev; } }
  take p as (v, a, b), g { free g; return b, 1; } else { return none<Node>@D, 0; }
}
fn find(D: domain, l: ptr<List>@D, v: u32) -> (opt<Node>@D) {
  let r = loop (cur = l.first) {
    match cur { none { break none<Node>@D; } some(p) {
      if p.value == v { break some(p); } else { continue p.next; } } }
  }
  return r;
}
fn sum(D: domain, l: ptr<List>@D) -> (u32) {
  let r = loop (cur = l.first, s = 0) {
    match cur { none { break s; } some(p) { continue p.next, s + p.value; } }
  }
  return r;
}
fn remove_all(D: domain, l: ptr<List>@D, v: u32) -> () {
  loop (cur = l.first) {
    match cur { none { break; } some(p) {
      if p.value == v {
        let (nx, ok) = remove(D, l, p);
        if ok == 1 { continue nx; } else { break; }
      } else { continue p.next; } } }
  }
}
fn clear(D: domain, l: ptr<List>@D) -> () {
  loop () { match l.first { none { break; } some(p) {
    let (nx, ok) = remove(D, l, p); if ok == 1 { continue; } else { break; } } } }
}
'''
MAIN = '''
fn main() -> () {
  domain D;
  alloc List as h {
    let l = init(h, D, none<Node>@D, none<Node>@D);
    loop () {
      let c = input();
      if c == 0 { break; } else {}
      let v = input();
      if c == 1 { let ok = push_front(D, l, v); out ok; } else {}
      if c == 2 { let ok = push_back(D, l, v); out ok; } else {}
      if c == 3 { match find(D, l, v) { none { out 0; } some(p) { let (n, ok) = remove(D, l, p); out ok; } } } else {}
      if c == 4 { remove_all(D, l, v); } else {}
      if c == 5 { out sum(D, l); } else {}
      continue;
    }
    clear(D, l);
    take l as (a, b), g { free g; } else {}
  } else {}
  finalize D;
}
'''
LIST = LIST.replace('match find(D', 'match find(D')
FULL = (LIST + MAIN).replace('match find(D, l, v) {', 'let f = find(D, l, v); match f {').replace('out sum(D, l);', 'let t = sum(D, l); out t;')

ok, bad = {}, {}
N1 = 'struct N { v: u32, next: link<N> }\n'
def one(body, s=N1): return s + 'fn main() -> () { domain D; ' + body + ' finalize D; }'
POPALL = '''loop (c = head) { match c { none { break; } some(p) {
  take p as (v, nx), g { free g; continue nx; } else { break; } } } }'''
BUILD = '''let head = loop (h = none<N>@D, i = input()) { if i == 0 { break h; } else {
  alloc N as g { let p = init(g, D, i, h); continue some(p), i - 1; } else { break h; } } }'''
WALK = 'let s = loop (c = head, s = 0) { match c { none { break s; } some(p) { continue p.next, s + p.v; } } } out s;'
# 1. read and walk 2. add in a loop 3. remove and release
ok['1_walk_fixed'] = one('''alloc N as g { let a = init(g, D, 1, none<N>@D); alloc N as h { let b = init(h, D, 2, some(a));
  let head = some(b); ''' + WALK + POPALL + '''} else { take a as (v, n), k { free k; } else {} } } else {}''')
ok['2_build_walk'] = one(BUILD + WALK + POPALL)
ok['3_full_dlist'] = FULL
# other shapes, same rules
ok['queue_tail'] = one('''alloc Q as q0 { let q = init(q0, D, none<N>@D, none<N>@D);
  loop (i = input()) { if i == 0 { break; } else { alloc N as g { let p = init(g, D, i, none<N>@D);
    match q.last { none { q.first = some(p); } some(t) { t.next = some(p); } } q.last = some(p); continue i - 1; } else { break; } } }
  loop () { match q.first { none { break; } some(p) { q.first = p.next; if same(q.last, some(p)) { q.last = none<N>@D; } else {}
    take p as (v, n), g { out v; free g; continue; } else { break; } } } }
  take q as (a, b), g { free g; } else {} } else {}''', N1 + 'struct Q { first: link<N>, last: link<N> }\n')
ok['ring'] = one('''alloc R as g0 { let s = init(g0, D, 0, none<R>@D, none<R>@D); s.prev = some(s); s.next = some(s);
  loop (i = input()) { if i == 0 { break; } else { alloc R as g { let p = init(g, D, i, s.prev, some(s));
    match s.prev { none {} some(t) { t.next = some(p); } } s.prev = some(p); continue i - 1; } else { break; } } }
  let t = loop (c = s.next, a = 0) { match c { none { break a; } some(p) { if same(p, s) { break a; } else { continue p.next, a + p.v; } } } }
  out t;
  loop () { match s.next { none { break; } some(p) { if same(p, s) { break; } else {
      s.next = p.next; match p.next { none {} some(n) { n.prev = some(s); } }
      take p as (v, a, b), g { free g; continue; } else { break; } } } } }
  s.prev = none<R>@D; s.next = none<R>@D; take s as (v, a, b), g { free g; } else {} } else {}''',
  'struct R { v: u32, prev: link<R>, next: link<R> }\n')
ok['tree'] = one('''alloc H as h0 { let h = init(h0, D, none<T>@D);
  loop (i = input()) { if i == 0 { break; } else { alloc T as g { let p = init(g, D, i, none<T>@D, none<T>@D);
    match h.root { none { h.root = some(p); } some(r) { loop (c = r) {
      if i < c.v { match c.l { none { c.l = some(p); break; } some(n) { continue n; } } }
      else { match c.r { none { c.r = some(p); break; } some(n) { continue n; } } } } } }
    continue input(); } else { break; } } }
  loop () { match h.root { none { break; } some(r) {      // rotate left child up, then drop the root
    match r.l { some_none } } } }
  take h as (x), g { free g; } else {} } else {}''', 'struct T { v: u32, l: link<T>, r: link<T> }\nstruct H { root: link<T> }\n').replace(
  'match r.l { some_none }', '''match r.l { none { h.root = r.r; take r as (v, a, b), g { out v; free g; continue; } else { break; } }
      some(l) { r.l = l.r; l.r = some(r); h.root = some(l); continue; } }''')
ok['reuse_slot'] = one(BUILD + '''match head { none {} some(p) { take p as (v, nx), g { let q = init(g, D, v + 7, nx); let head = some(q); ''' + WALK + POPALL + '} else {} } }')
ok['head_local_same'] = one(BUILD + '''let head = loop (h = head, i = input()) { if i == 0 { break h; } else {
  let (pre, hit) = loop (pre = none<N>@D, c = h) { match c { none { break none<N>@D, none<N>@D; } some(p) { if p.v == i { break pre, some(p); } else { continue some(p), p.next; } } } }
  match hit { none { continue h, input(); } some(p) {
    if same(h, some(p)) { take p as (v, nx), g { free g; continue nx, input(); } else { break none<N>@D; } }
    else { match pre { none {} some(a) { a.next = p.next; } } take p as (v, nx), g { free g; continue h, input(); } else { break h; } } } } } }''' + WALK + POPALL)
ok['two_lists'] = one('''domain E; alloc N as g { let a = init(g, D, 1, none<N>@D); alloc N as h { let b = init(h, E, 2, none<N>@E);
  take a as (v, n), k { free k; } else {} out b.v; take b as (v, n), k { free k; } else {} } else { take a as (v, n), k { free k; } else {} } } else {} finalize E;''')
ok['split_join'] = one('alloc N as g { split g as a, s; join a, s as h; free h; } else {}')
# outcomes decided at run time: (source, expected behaviour)
rt = {}
rt['not_unlinked'] = FULL.replace('  match p.prev { none { l.first = p.next; } some(a) { a.next = p.next; } }\n', '', 1), 'refused'
rt['half_unlinked'] = FULL.replace('b.prev = p.prev;', '', 1), 'refused'
rt['leak_nodes'] = FULL.replace('    clear(D, l);\n', ''), 'trap'
rt['third_link'] = one('''alloc N as g { let a = init(g, D, 1, none<N>@D); alloc N as h { let b = init(h, D, 2, some(a));
   take a as (v, n), k { free k; } else { out 99; take b as (v, n), k { free k; } else {} take a as (v, n), k { free k; } else {} } }
   else { take a as (v, n), k { free k; } else {} } } else {}'''), 'refused'
# faults
A2 = 'alloc N as g { let a = init(g, D, 1, none<N>@D); alloc N as h { let b = init(h, D, 2, none<N>@D); %s } else {} } else {}'
T = lambda p: f'take {p} as (v, n), k {{ free k; }} else {{}} '
bad['use_after_end'] = one('alloc N as g { let a = init(g, D, 1, none<N>@D); take a as (v, n), k { free k; out a.v; } else {} } else {}'), 'LIVE'
bad['double_end'] = one('alloc N as g { let a = init(g, D, 1, none<N>@D); ' + T('a')*2 + '} else {}'), 'LIVE'
bad['double_free'] = one('alloc N as g { free g; free g; } else {}'), 'AFFINE'
bad['grant_leak'] = one('alloc N as g { } else {}'), 'AFFINE'
bad['taken_grant_leak'] = one('alloc N as g { let a = init(g, D, 1, none<N>@D); take a as (v, n), k { } else {} } else {}'), 'AFFINE'
bad['fail_path_leak'] = one('alloc N as g { alloc N as h { free h; free g; } else {} } else {}'), 'AFFINE'
bad['cross_domain_link'] = one('domain E; alloc N as g { let a = init(g, D, 1, none<N>@D); alloc N as h { let b = init(h, E, 2, none<N>@E); a.next = some(b); } else {} } else {} finalize E;'), 'DOMAIN'
bad['foreign_list'] = FULL.replace('fn main() -> () {\n  domain D;', 'fn main() -> () {\n  domain D; domain E;').replace('let (n, ok) = remove(D, l, p); out ok;', 'let (n, ok) = remove(E, l, p); out ok;').replace('finalize D;', 'finalize D; finalize E;'), 'DOMAIN'
bad['other_allocation'] = one('alloc N as g { alloc N as h { split g as a, s; split h as b, t; join a, t as x; join b, s as y; free x; free y; } else { free g; } } else {}'), 'BACKING'
bad['stale_next'] = FULL.replace('let (nx, ok) = remove(D, l, p);\n        if ok == 1 { continue nx; }', 'let nx = p.next; let (n2, ok) = remove(D, l, p);\n        if ok == 1 { continue nx; }'), 'LIVE'
bad['stale_cursor'] = FULL.replace('        if ok == 1 { continue nx; } else { break; }\n      } else { continue p.next; }', '        if ok == 1 { continue p.next; } else { break; }\n      } else { continue p.next; }'), 'LIVE'
bad['stale_local_head'] = one(BUILD + 'match head { none {} some(p) { take p as (v, nx), g { free g; } else {} } }' + WALK), 'LIVE'
bad['stale_only_2nd_round'] = one(BUILD + '''match head { none {} some(p) { loop (i = input()) { if i == 0 { break; } else { out p.v;
   match p.next { none { break; } some(q) { p.next = none<N>@D; take q as (v, n), k { free k; } else {} continue i - 1; } } } } } }''' + POPALL), 'LIVE'
bad['stale_store'] = one(A2 % ('take a as (v, n), k { free k; b.next = some(a); } else {} ' + T('b'))), 'LIVE'
bad['kept_handle'] = FULL.replace('    clear(D, l);\n', '    let f = find(D, l, 1); clear(D, l); match f { none {} some(p) { out p.value; } }\n'), 'LIVE'
bad['finalized_domain'] = one('alloc N as g { finalize D; let a = init(g, D, 1, none<N>@D); } else {}'), 'AFFINE'
bad['same_domain_twice'] = N1 + '''fn f(A: domain, B: domain, p: ptr<N>@A, q: ptr<N>@B) -> (u32) { take p as (v, n), k { free k; } else {} return q.v; }
fn main() -> () { domain D; alloc N as g { let a = init(g, D, 1, none<N>@D); let r = f(D, D, a, a); } else {} finalize D; }''', 'DOMAIN'
SETF = N1 + 'fn gone(S: set) -> () { finalize S; }\nfn pass(S: set) -> (own S) { return S; }\n'
def oneset(b): return SETF + 'fn main() -> () { domain D; domain E; ' + b + ' }'
ok['set_moved_through'] = oneset('alloc N as g { let a = init(g, D, 1, none<N>@D); let D = pass(D); out a.v; take a as (v, n), k { free k; } else {} } else {} gone(D); finalize E;')
bad['set_gone_in_callee'] = oneset('alloc N as g { let a = init(g, D, 1, none<N>@D); gone(D); out a.v; } else { gone(D); } finalize E;'), 'LIVE'
bad['set_used_after_move'] = oneset('gone(D); gone(D); finalize E;'), 'AFFINE'
bad['set_dropped'] = oneset('gone(D);'), 'AFFINE'
bad['loop_swaps_sets'] = oneset('let (s, t) = loop (s = D, t = E, i = input()) { if i == 0 { break s, t; } else { continue t, s, i - 1; } } finalize s; finalize t;'), 'TYPE'
bad['branch_picks_a_set'] = oneset('let (s, t) = if input() == 0 { yield D, E; } else { yield E, D; } finalize s; finalize t;'), 'TYPE'
# safe, yet refused: the precision limit of this rule set
prec = {}
prec['two_known_nodes_from_links'] = one(A2 % '''a.next = some(b); match a.next { none {} some(x) { a.next = none<N>@D;
   take x as (v, n), k { free k; out a.v; } else {} } } ''' + ''), 'a.v after ending x (x was read from a link; x != a not recorded)'
prec['handle_kept_over_other_removal'] = FULL.replace('    clear(D, l);\n', '''    let f = find(D, l, 1); let h = find(D, l, 2);
    match f { none {} some(p) { match h { none {} some(q) { let (n, ok) = remove(D, l, q); out p.value; } } } } clear(D, l);\n'''), 'p and q hold different values, but that is not a pointer fact'
prec['handle_checked_by_same'] = prec['handle_kept_over_other_removal'][0].replace('let (n, ok) = remove(D, l, q); out p.value;', 'if same(p, q) {} else { let (n, ok) = remove(D, l, q); out p.value; }'), 'ACCEPT'
