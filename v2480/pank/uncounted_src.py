"""数えない版のS3と変更1〜3（Bの試作の言葉）。Mの案（#2480 issuecomment-8023523482）の形：
リンクを書く関数は insert_after と remove_node の2つ、`unchecked` の解放は remove_node の1か所。
追加をO(1)にするため、先頭と末尾に番人のノードを1つずつ置く。末尾の番人も insert_after で作るので、書く関数は増えない。
`take … else` の else は数える版の名残で、Releaseでは通らず、Debugでは通る前に止まる。"""
BY = ('insert_after', 'remove_node')            # Node の next と prev の `by (…)` にあたる
LIB = '''
struct Node { key: u32, prev: link<Node>, next: link<Node> }
fn insert_after(D: domain, p: ptr<Node>@D, key: u32) -> (u32) {
  alloc Node as g { let e = init(g, D, key, none<Node>@D, none<Node>@D);
    let after = p.next; e.prev = some(p); e.next = after; p.next = some(e);
    match after { none {} some(n) { n.prev = some(e); } } return 1; } else { return 0; }
}
fn remove_node(S: set, x: ptr<Node>@S) -> (own S) {
  let n = x.next; let p = x.prev; x.next = none<Node>@S; x.prev = none<Node>@S;
  match p { none {} some(q) { q.next = n; } }
  match n { none {} some(q) { q.prev = p; } }
  take x as (k, a, b), g { free g; return S; } else { return S; }
}
fn list_append(D: domain, tail: ptr<Node>@D, key: u32) -> (u32) {
  match tail.prev { none { return 0; } some(last) { let ok = insert_after(D, last, key); return ok; } }
}
fn list_find(D: domain, head: ptr<Node>@D, tail: ptr<Node>@D, key: u32) -> (opt<Node>@D) {
  let r = loop (cur = head.next) { match cur { none { break none<Node>@D; } some(p) {
    if same(p, tail) { break none<Node>@D; } else {}
    if p.key == key { break some(p); } else { continue p.next; } } } }
  return r;
}
fn list_remove(S: set, head: ptr<Node>@S, tail: ptr<Node>@S, x: ptr<Node>@S) -> (own S, u32) {
  if same(x, head) { return S, 0; } else {}
  if same(x, tail) { return S, 0; } else { let s = remove_node(S, x); return s, 1; }
}
fn list_remove_all(S: set, head: ptr<Node>@S, tail: ptr<Node>@S, key: u32) -> (own S, u32) {
  let (s, n) = loop (s = S, cur = head.next, n = 0) { match cur { none { break s, n; } some(x) {
    if same(x, tail) { break s, n; } else {}
    let nx = x.next;
    if x.key == key { if same(nx, some(x)) { break s, n; } else {
      let (t, ok) = list_remove(s, head, tail, x); if ok == 1 { continue t, nx, n + 1; } else { break t, n; } } }
    else { continue s, nx, n; } } } }
  return s, n;
}
fn list_clear(S: set, head: ptr<Node>@S, tail: ptr<Node>@S) -> (own S) {
  let s = loop (s = S) { match head.next { none { break s; } some(x) {
    let (t, ok) = list_remove(s, head, tail, x); if ok == 1 { continue t; } else { break t; } } } }
  return s;
}
'''
APP = '''
fn print_list(D: domain, head: ptr<Node>@D, tail: ptr<Node>@D) -> () {
  out 1112;
  loop (c = head.next) { match c { none { break; } some(p) { if same(p, tail) { break; } else { out p.key; continue p.next; } } } }
  out 1124;
  loop (c = tail.prev) { match c { none { break; } some(p) { if same(p, head) { break; } else { out p.key; continue p.prev; } } } }
  out 1010;
}
fn serve(S: set, head: ptr<Node>@S, tail: ptr<Node>@S) -> (own S) {
  let s = loop (s = S) {
    let op = input();
    if op == 0 { break s; } else {}
    if op == 97 { let k = input(); let ok = list_append(s, tail, k); out 1097; out ok; out 1010; continue s; } else {}
    if op == 100 { let k = input(); let f = list_find(s, head, tail, k);
      match f { none { out 1100; out 0; out 1010; continue s; } some(p) {
        let (t, ok) = list_remove(s, head, tail, p); out 1100; out 1; out 1010; continue t; } } } else {}
    if op == 114 { let k = input(); let (t, n) = list_remove_all(s, head, tail, k); out 1114; out n; out 1010; continue t; } else {}
    if op == 112 { print_list(s, head, tail); continue s; } else {}
    if op == 99 { let t = list_clear(s, head, tail); out 1099; out 1010; continue t; } else {}
    //OPS
    continue s;
  }
  let t = list_clear(s, head, tail);
  return t;
}
fn main() -> () {
  domain D;
  alloc Node as g { let head = init(g, D, 0, none<Node>@D, none<Node>@D); let ok = insert_after(D, head, 0);
    match head.next { none { let s = remove_node(D, head); finalize s; } some(tail) {
      if same(head, tail) { return ; } else {}
      let s = serve(D, head, tail);
      if same(head, tail) { return ; } else { let a = remove_node(s, head); let b = remove_node(a, tail); finalize b; } } }
  } else { finalize D; }
}
'''.replace('      if same(head, tail) { return ; } else {}\n', '').replace('if same(head, tail) { return ; } else {', 'if same(head, tail) { let a = remove_node(s, head); finalize a; } else {')
CORE = LIB + APP
CH = {
 'change1': CORE.replace('fn serve', '''fn remove_largest(S: set, head: ptr<Node>@S, tail: ptr<Node>@S) -> (own S, u32) {
  let best = loop (c = head.next, best = none<Node>@S) { match c { none { break best; } some(p) {
    if same(p, tail) { break best; } else {}
    match best { none { continue p.next, some(p); } some(b) { if b.key < p.key { continue p.next, some(p); } else { continue p.next, best; } } } } } }
  match best { none { return S, 1999; } some(b) { let k = b.key; let (s, ok) = list_remove(S, head, tail, b); return s, k; } }
}
fn serve''').replace('//OPS', 'if op == 103 { let (t, k) = remove_largest(s, head, tail); out 1103; out k; out 1010; continue t; } else {}'),
 'change2': (LIB + '''fn list_count(D: domain, head: ptr<Node>@D, tail: ptr<Node>@D, key: u32) -> (u32) {
  let r = loop (c = head.next, n = 0) { match c { none { break n; } some(p) { if same(p, tail) { break n; } else {}
    if p.key == key { continue p.next, n + 1; } else { continue p.next, n; } } } }
  return r; }''' + APP).replace('//OPS', 'if op == 110 { let k = input(); let n = list_count(s, head, tail, k); out 1110; out n; out 1010; continue s; } else {}'),
 # insert_after が既にあるので、変更3はライブラリを触らない
 'change3': CORE.replace('//OPS', '''if op == 105 { let k = input(); let j = input(); let f = list_find(s, head, tail, k);
      match f { none { out 1105; out 0; out 1010; continue s; } some(p) { let ok = insert_after(s, p, j); out 1105; out ok; out 1010; continue s; } } } else {}'''),
}
def by_ok(prog, by=BY):
    """`by` の規則1：link への書込みは、並べた関数の本文だけ。規則3：解放も同じ型の全リンクに by がある時だけ（この型は両方にある）"""
    structs, fns = prog; bad = set()
    link = {f for fs in structs.values() for f, t in fs if t}
    def walk(n, x):
        if isinstance(x, (tuple, list)):
            if len(x) == 4 and x[0] == 'set' and x[2] in link and n not in by: bad.add(n)
            for y in x: walk(n, y)
    for n, f in fns.items(): walk(n, f[2])
    return sorted(bad)
