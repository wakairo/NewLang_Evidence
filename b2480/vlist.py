"""V's fixed sample (#2480 S1..S4, changes 1..3) in the model's words. The set is moved in and out, as in M's candidate 1."""
LIB = '''
struct Node { key: u32, prev: link<Node>, next: link<Node> }
fn list_append(D: domain, head: opt<Node>@D, tail: opt<Node>@D, key: u32) -> (opt<Node>@D, opt<Node>@D, u32) {
  alloc Node as g {
    let p = init(g, D, key, tail, none<Node>@D);
    match tail { none { return some(p), some(p), 1; } some(t) { t.next = some(p); return head, some(p), 1; } }
  } else { return head, tail, 0; }
}
fn list_find(D: domain, head: opt<Node>@D, key: u32) -> (opt<Node>@D) {
  let r = loop (cur = head) { match cur { none { break none<Node>@D; } some(p) {
    if p.key == key { break some(p); } else { continue p.next; } } } }
  return r;
}
// returns the set, new head, new tail, the following node, and 1 when released
fn list_remove(S: set, head: opt<Node>@S, tail: opt<Node>@S, p: ptr<Node>@S) -> (own S, opt<Node>@S, opt<Node>@S, opt<Node>@S, u32) {
  let h = if same(head, some(p)) { yield p.next; } else { yield head; }
  let t = if same(tail, some(p)) { yield p.prev; } else { yield tail; }
  match p.prev { none {} some(a) { a.next = p.next; } }
  match p.next { none {} some(b) { b.prev = p.prev; } }
  if same(h, some(p)) { return S, head, tail, none<Node>@S, 0; } else {}
  if same(t, some(p)) { return S, head, tail, none<Node>@S, 0; } else {
    take p as (k, a, b), g { free g; return S, h, t, b, 1; } else { return S, head, tail, none<Node>@S, 0; } }
}
fn list_remove_all(S: set, head: opt<Node>@S, tail: opt<Node>@S, key: u32) -> (own S, opt<Node>@S, opt<Node>@S, u32) {
  let (s, h, t, n) = loop (s = S, h = head, t = tail, cur = head, n = 0) {
    match cur { none { break s, h, t, n; } some(p) {
      if p.key == key {
        let (s2, h2, t2, nx, ok) = list_remove(s, h, t, p);
        if ok == 1 { continue s2, h2, t2, nx, n + 1; } else { break s2, h2, t2, n; }
      } else { continue s, h, t, p.next, n; } } } }
  return s, h, t, n;
}
fn list_clear(S: set, head: opt<Node>@S, tail: opt<Node>@S) -> (own S, opt<Node>@S, opt<Node>@S) {
  let (s, h, t) = loop (s = S, h = head, t = tail) {
    match h { none { break s, h, t; } some(p) {
      let (s2, h2, t2, nx, ok) = list_remove(s, h, t, p);
      if ok == 1 { continue s2, h2, t2; } else { break s2, h2, t2; } } } }
  return s, h, t;
}
'''
APP = '''
fn print_list(D: domain, head: opt<Node>@D, tail: opt<Node>@D) -> () {
  out 1112;
  loop (c = head) { match c { none { break; } some(p) { out p.key; continue p.next; } } }
  out 1124;
  loop (c = tail) { match c { none { break; } some(p) { out p.key; continue p.prev; } } }
  out 1010;
}
fn main() -> () {
  domain D;
  let (s, h, t) = loop (s = D, h = none<Node>@D, t = none<Node>@D) {
    let op = input();
    if op == 0 { break s, h, t; } else {}
    if op == 97 { let k = input(); let (h2, t2, ok) = list_append(s, h, t, k); out 1097; out ok; out 1010; continue s, h2, t2; } else {}
    if op == 100 { let k = input(); let f = list_find(s, h, k);
      match f { none { out 1100; out 0; out 1010; continue s, h, t; } some(p) {
        let (s2, h2, t2, nx, ok) = list_remove(s, h, t, p); out 1100; out 1; out 1010; continue s2, h2, t2; } } } else {}
    if op == 114 { let k = input(); let (s2, h2, t2, n) = list_remove_all(s, h, t, k); out 1114; out n; out 1010; continue s2, h2, t2; } else {}
    if op == 112 { print_list(s, h, t); continue s, h, t; } else {}
    if op == 99 { let (s2, h2, t2) = list_clear(s, h, t); out 1099; out 1010; continue s2, h2, t2; } else {}
    /*OPS*/
    continue s, h, t;
  }
  let (s2, h2, t2) = list_clear(s, h, t);
  finalize s2;
}
'''
APP = APP.replace('/*OPS*/', '//OPS')
CORE = LIB + APP
CH = {
 'change1': CORE.replace('fn main', '''fn remove_largest(S: set, head: opt<Node>@S, tail: opt<Node>@S) -> (own S, opt<Node>@S, opt<Node>@S, u32) {
  match head { none { return S, head, tail, 1999; } some(first) {
    let best = loop (c = head, best = first) { match c { none { break best; } some(p) {
      if best.key < p.key { continue p.next, p; } else { continue p.next, best; } } } }
    let k = best.key;
    let (s, h, t, nx, ok) = list_remove(S, head, tail, best);
    return s, h, t, k; } }
}
fn main''').replace('//OPS', 'if op == 103 { let (s2, h2, t2, k) = remove_largest(s, h, t); out 1103; out k; out 1010; continue s2, h2, t2; } else {}'),
 'change2': (LIB + '''fn list_count(D: domain, head: opt<Node>@D, key: u32) -> (u32) {
  let r = loop (c = head, n = 0) { match c { none { break n; } some(p) { if p.key == key { continue p.next, n + 1; } else { continue p.next, n; } } } }
  return r; }''' + APP).replace('//OPS', 'if op == 110 { let k = input(); let n = list_count(s, h, k); out 1110; out n; out 1010; continue s, h, t; } else {}'),
 'change3': (LIB + '''fn list_insert_after(D: domain, tail: opt<Node>@D, p: ptr<Node>@D, key: u32) -> (opt<Node>@D, u32) {
  alloc Node as g { let q = init(g, D, key, some(p), p.next);
    match p.next { none { p.next = some(q); return some(q), 1; } some(n) { n.prev = some(q); p.next = some(q); return tail, 1; } }
  } else { return tail, 0; } }''' + APP).replace('//OPS', '''if op == 105 { let k = input(); let j = input(); let f = list_find(s, h, k);
      match f { none { out 1105; out 0; out 1010; continue s, h, t; } some(p) {
        let (t2, ok) = list_insert_after(s, t, p, j); out 1105; out ok; out 1010; continue s, h, t2; } } } else {}''')}
# S4: two lists and one remembered node. Lists are roots of the same set, so their ends are links, not local pointers.
EXT = '''
struct Node { key: u32, prev: link<Node>, next: link<Node> }
struct List { first: link<Node>, last: link<Node> }
fn link_last(D: domain, l: ptr<List>@D, p: ptr<Node>@D) -> () {
  p.prev = l.last; p.next = none<Node>@D;
  match l.last { none { l.first = some(p); } some(t) { t.next = some(p); } } l.last = some(p); return ;
}
fn unlink(D: domain, l: ptr<List>@D, p: ptr<Node>@D) -> () {
  match p.prev { none { l.first = p.next; } some(a) { a.next = p.next; } }
  match p.next { none { l.last = p.prev; } some(b) { b.prev = p.prev; } } return ;
}
fn append(D: domain, l: ptr<List>@D, key: u32) -> (u32) {
  alloc Node as g { let p = init(g, D, key, none<Node>@D, none<Node>@D); link_last(D, l, p); return 1; } else { return 0; }
}
fn find(D: domain, l: ptr<List>@D, key: u32) -> (opt<Node>@D) {
  let r = loop (cur = l.first) { match cur { none { break none<Node>@D; } some(p) {
    if p.key == key { break some(p); } else { continue p.next; } } } }
  return r;
}
fn move(D: domain, from: ptr<List>@D, to: ptr<List>@D, p: ptr<Node>@D) -> () { unlink(D, from, p); link_last(D, to, p); return ; }
fn remove(D: domain, l: ptr<List>@D, p: ptr<Node>@D) -> (u32) {
  unlink(D, l, p); take p as (k, a, b), g { free g; return 1; } else { return 0; }
}
// the remembered node is an ordinary local pointer; one comparison keeps it usable
fn drop(D: domain, l: ptr<List>@D, kept: opt<Node>@D, p: ptr<Node>@D) -> (opt<Node>@D) {
  let k = if same(kept, some(p)) { yield none<Node>@D; } else { yield kept; }
  if same(k, some(p)) { return none<Node>@D; } else { let ok = remove(D, l, p); return k; }
}
fn clear(D: domain, l: ptr<List>@D) -> () {
  loop () { match l.first { none { break; } some(p) { let ok = remove(D, l, p); if ok == 1 { continue; } else { break; } } } }
}
fn print_list(D: domain, name: u32, l: ptr<List>@D) -> () {
  out name;
  loop (c = l.first) { match c { none { break; } some(p) { out p.key; continue p.next; } } }
  out 1124;
  loop (c = l.last) { match c { none { break; } some(p) { out p.key; continue p.prev; } } }
  out 1010;
}
fn serve(D: domain, act: ptr<List>@D, idle: ptr<List>@D) -> () {
  loop (kept = none<Node>@D, in = 0) {
    let op = input();
    if op == 0 { break; } else {}
    if op == 97 { let k = input(); let ok = append(D, act, k); out 1097; out ok; out 1010; continue kept, in; } else {}
    if op == 112 { print_list(D, 1112, act); continue kept, in; } else {}
    if op == 113 { print_list(D, 1113, idle); continue kept, in; } else {}
    if op == 120 { match kept { none { out 1120; out 0; out 1010; continue kept, in; } some(p) {
      let k = if in == 0 { let k = drop(D, act, kept, p); yield k; } else { let k = drop(D, idle, kept, p); yield k; }
      out 1120; out 1; out 1010; continue k, in; } } } else {}
    let k = input(); let f = find(D, act, k);
    if op == 100 { match f { none { out 1100; out 0; out 1010; continue kept, in; } some(p) {
      let k2 = drop(D, act, kept, p); out 1100; out 1; out 1010; continue k2, in; } } } else {}
    if op == 109 { match f { none { out 1109; out 0; out 1010; continue kept, in; } some(p) {
      move(D, act, idle, p); out 1109; out 1; out 1010; if same(kept, some(p)) { continue kept, 1; } else { continue kept, in; } } } } else {}
    if op == 104 { match f { none { out 1104; out 0; out 1010; continue f, 0; } some(p) { out 1104; out 1; out 1010; continue f, 0; } } } else {}
    continue kept, in;
  }
  clear(D, act); clear(D, idle);
}
fn main() -> () {
  domain D;
  alloc List as g1 { let act = init(g1, D, none<Node>@D, none<Node>@D);
    alloc List as g2 { let idle = init(g2, D, none<Node>@D, none<Node>@D);
      serve(D, act, idle);
      take idle as (a, b), k { free k; } else {}
    } else {}
    take act as (a, b), k { free k; } else {}
  } else {}
  finalize D;
}
'''
# the same mistakes as V's list, put in where the model has the matching line (B's reading; V decides the official ones)
def f(a, b, src=CORE, n=1):
    assert src.count(a) == n, (src.count(a), a); return src.replace(a, b)
RM = 'take p as (k, a, b), g { free g; return S, h, t, b, 1; }'
F = {
 'D1': f(RM, 'take p as (k, a, b), g { free g; free g; return S, h, t, b, 1; }'),
 'D2': f('list_remove(s, h, t, p); out 1100;', 'list_remove(s, h, t, p); let (s3, h3, t3, n3, o3) = list_remove(s2, h2, t2, p); out 1100;'),
 'U1': f('continue s2, h2, t2, nx, n + 1;', 'continue s2, h2, t2, p.next, n + 1;'),
 'U2': f('if ok == 1 { continue s2, h2, t2; } else', 'if ok == 1 { continue s2, p.next, t2; } else'),
 'U3': f('list_remove(s, h, t, p); out 1100; out 1;', 'list_remove(s, h, t, p); out 1100; out p.key;'),
 'U4': f('{ none { break s, h, t; } some(p) {\n      let (s2, h2', '{ none { break s, head, tail; } some(p) {\n      let (s2, h2'),
 'L1': f(RM + ' else { return S, head, tail, none<Node>@S, 0; }', 'return S, h, t, p.next, 1;'),
 'L2': f('  let (s2, h2, t2) = list_clear(s, h, t);\n  finalize s2;', '  finalize s;'),
 'L3': f('if ok == 1 { continue s2, h2, t2; } else { break s2, h2, t2; }', 'break s2, none<Node>@S, none<Node>@S;'),
 'S1': f('  match p.prev { none {} some(a) { a.next = p.next; } }\n  match p.next { none {} some(b) { b.prev = p.prev; } }\n', ''),
 'S2': f('  match p.next { none {} some(b) { b.prev = p.prev; } }\n', ''),
 'S3': f('if same(head, some(p)) { yield p.next; } else { yield head; }', 'if 0 == 0 { yield head; } else { yield head; }'),
 'S3 (compare also dropped)': f('  if same(h, some(p)) { return S, head, tail, none<Node>@S, 0; } else {}\n', '', f('if same(head, some(p)) { yield p.next; } else { yield head; }', 'if 0 == 0 { yield head; } else { yield head; }')),
 'S4': f('if same(tail, some(p)) { yield p.prev; } else { yield tail; }', 'if 0 == 0 { yield tail; } else { yield tail; }'),
 'W1': f(RM + ' else { return S, head, tail, none<Node>@S, 0; } }', 'match p.next { none { return S, h, t, none<Node>@S, 1; } some(o) { take o as (k, a, b), g { free g; return S, h, t, b, 1; } else { return S, head, tail, none<Node>@S, 0; } } } }'),
 'A1': f('  } else { return head, tail, 0; }\n}\nfn list_find', '  } else { let p = init(g, D, key, tail, none<Node>@D); return head, some(p), 0; }\n}\nfn list_find'),
 'A2': f('out 1097; out ok; out 1010; continue s, h2, t2;', 'out 1097; out ok; out 1010; if ok == 0 { finalize s; return ; } else { continue s, h2, t2; }'),
 'A3': f('  } else { return head, tail, 0; }\n}\nfn list_find', '  } else { return head, none<Node>@D, 0; }\n}\nfn list_find'),
 'X1': f('let k = drop(D, idle, kept, p); yield k;', 'let k = drop(D, act, kept, p); yield k;', EXT),
 'X2': f('  if same(k, some(p)) { return none<Node>@D; } else { let ok = remove(D, l, p); return k; }', '  let ok = remove(D, l, p); return kept;', EXT),
 'X3': f('{ unlink(D, from, p); link_last(D, to, p); return ; }', '{ link_last(D, to, p); return ; }', EXT),
 'X4': f('clear(D, idle);\n', '\n', EXT),
 'X5': f('link_last(D, to, p); return ; }', 'link_last(D, to, p); link_last(D, to, p); return ; }', EXT),
 'G1': f('if p.key == key { break some(p); } else { continue p.next; }', 'if p.key < key { continue p.next; } else { break some(p); }'),
}
