"""数えない版の `join` の形（M、#2480 issuecomment-8023686501 の2章）。リンクを書くのは join だけ、`unchecked` は try_remove の1か所。
それより上の関数と利用者は uncounted_src.py（直接書く形）と同じで、番人の置き方も同じ。"""
import uncounted_src as U
BY = ('join2',)       # 試作の言葉では join が予約語なので join2 と書く
OLD = U.LIB[U.LIB.index('fn insert_after'):U.LIB.index('fn list_append')]
NEW = '''fn join2(D: domain, a: opt<Node>@D, b: opt<Node>@D) -> () {
  match a { none {} some(p) { match p.next { none {} some(old) { old.prev = none<Node>@D; } } p.next = b; } }
  match b { none {} some(q) { match q.prev { none {} some(old) { old.next = none<Node>@D; } } q.prev = a; } }
  return ;
}
fn try_remove(S: set, x: ptr<Node>@S) -> (own S, u32) {
  match x.next { none {} some(n) { return S, 0; } }
  match x.prev { none {} some(p) { return S, 0; } }
  take x as (k, a, b), g { free g; return S, 1; } else { return S, 0; }
}
fn insert_after(D: domain, p: ptr<Node>@D, key: u32) -> (u32) {
  alloc Node as g { let e = init(g, D, key, none<Node>@D, none<Node>@D);
    let n = p.next; join2(D, some(e), n); join2(D, some(p), some(e)); return 1; } else { return 0; }
}
fn unlink(D: domain, x: ptr<Node>@D) -> () { join2(D, x.prev, x.next); return ; }
'''
def conv(src):
    for a, b in ((OLD, NEW), ('let s = remove_node(S, x); return s, 1;', 'unlink(S, x); let (s, ok) = try_remove(S, x); return s, ok;'),
                 ('none { let s = remove_node(D, head); finalize s; }', 'none { let (s, ok) = try_remove(D, head); finalize s; }'),
                 ('let a = remove_node(s, head); finalize a;', 'unlink(s, head); let (a, ok) = try_remove(s, head); finalize a;'),
                 ('let a = remove_node(s, head); let b = remove_node(a, tail); finalize b;', 'unlink(s, head); let (a, o1) = try_remove(s, head); let (b, o2) = try_remove(a, tail); finalize b;')):
        assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
    return src
CORE = conv(U.CORE); CH = {k: conv(s) for k, s in U.CH.items()}
