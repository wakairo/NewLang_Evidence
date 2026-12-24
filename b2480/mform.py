"""M's completed form (first draft's functions + remove_all of the second version), with V's commands. root is a node."""
import vlist as L
SRC='''
struct Node { key: u32, next: link<Node>, prev: link<Node> }
fn insert_after(D: domain, p: ptr<Node>@D, key: u32) -> (u32) {
  alloc Node as g { let e = init(g, D, key, none<Node>@D, none<Node>@D);
    let after = p.next; e.prev = some(p); e.next = after; p.next = some(e);
    match after { none {} some(n) { n.prev = some(e); } } return 1; } else { return 0; }
}
fn unlink(D: domain, e: ptr<Node>@D) -> () {
  let n = e.next; let p = e.prev; e.next = none<Node>@D; e.prev = none<Node>@D;
  match p { none {} some(q) { q.next = n; } } match n { none {} some(q) { q.prev = p; } } return ;
}
fn find(D: domain, root: ptr<Node>@D, key: u32) -> (opt<Node>@D) {
  let r = loop (cur = root.next) { match cur { none { break none<Node>@D; } some(x) {
    if x.key == key { break some(x); } else { continue x.next; } } } }
  return r;
}
fn remove_node(S: set, root: ptr<Node>@S, x: ptr<Node>@S) -> (own S, u32) {
  if same(x, root) { return S, 0; } else { unlink(S, x);
    take x as (k, a, b), g { free g; return S, 1; } else { return S, 0; } }
}
fn remove_key(S: set, root: ptr<Node>@S, key: u32) -> (own S, u32) {
  let found = find(S, root, key);
  match found { none { return S, 0; } some(x) { let (s, done) = remove_node(S, root, x); return s, done; } }
}
fn drain(S: set, root: ptr<Node>@S) -> (own S) {
  let s = loop (now = S) { match root.next { none { break now; } some(x) {
    let (t, done) = remove_node(now, root, x); if done == 1 { continue t; } else { break t; } } } }
  return s;
}
fn remove_all(S: set, root: ptr<Node>@S, key: u32) -> (own S, u32) {
  let (s, n) = loop (now = S, cur = root.next, n = 0) { match cur { none { break now, n; } some(x) {
    let nx = x.next;
    if x.key == key { match nx {
        none { let (t, done) = remove_node(now, root, x); break t, n + done; }
        some(m) { if same(m, x) { break now, n; } else {
          let (t, done) = remove_node(now, root, x); continue t, some(m), n + done; } } } }
    else { continue now, nx, n; } } } }
  return s, n;
}
'''
RUN='''
fn last(D: domain, root: ptr<Node>@D) -> (ptr<Node>@D) {
  let r = loop (p = root) { match p.next { none { break p; } some(n) { continue n; } } } return r;
}
fn print_list(D: domain, root: ptr<Node>@D) -> () {
  out 1112; loop (c = root.next) { match c { none { break; } some(p) { out p.key; continue p.next; } } }
  out 1124; let e = last(D, root);
  loop (p = e) { if same(p, root) { break; } else { out p.key; match p.prev { none { break; } some(q) { continue q; } } } }
  out 1010; return ;
}
fn main() -> () { domain D;
  alloc Node as g0 { let root = init(g0, D, 0, none<Node>@D, none<Node>@D);
    let s = loop (s = D) { let op = input(); if op == 0 { break s; } else {}
      if op == 112 { print_list(s, root); continue s; } else {}
      if op == 99 { let t = drain(s, root); out 1099; out 1010; continue t; } else {}
      let k = input();
      if op == 97 { let e = last(s, root); let ok = insert_after(s, e, k); out 1097; out ok; out 1010; continue s; } else {}
      if op == 100 { let (t, done) = remove_key(s, root, k); out 1100; out done; out 1010; continue t; } else {}
      if op == 114 { let (t, n) = remove_all(s, root, k); out 1114; out n; out 1010; continue t; } else {}
      continue s; }
    let t = drain(s, root); take root as (k, a, b), g { free g; } else {} finalize t;
  } else { finalize D; } }
'''
M=SRC+RUN
if __name__=='__main__':
    from v import *
    for mode in ([],['m2']):
        c=Checker(parse(M),mode); print("M's form",mode,c.check(),runs(c,[x for x in CASES['core'] if x['name']!='many'],SAN,1)[0])
    from samples import ok,FULL
    from mini import check
    print("samples refused with only M's facts:",[k for k,x in list(ok.items())+[('V core',L.CORE),('V ext',L.EXT)]+list(L.CH.items()) if not check(x,['m2'])[0]])
