struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, key: u32 }
fn insert_after(p: ptr<Node>, key: u32, s: ref<read, LifetimeDomain>) -> u32 {
  let rp = ref_from_ptr(read, p, s);
  let after = read(rp@next);
  match b2480_add(Node { next: after, prev: Option<ptr<Node>>::Some(p), key: key }, s) {
    None => { u32(0) },
    Some(e) => {
      let wp = ref_from_ptr(write, p, s);
      store(wp@next, Option<ptr<Node>>::Some(e));
      match after { None => { unit }, Some(n) => { let wn = ref_from_ptr(write, n, s); store(wn@prev, Option<ptr<Node>>::Some(e)); } };
      u32(1)
    }
  }
}
fn remove_node(x: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit {
  let rx = ref_from_ptr(read, x, s);
  let n = read(rx@next);
  let p = read(rx@prev);
  match p { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@next, n); } };
  match n { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@prev, p); } };
  b2480_release(x, s);
}
fn list_append(tail: ptr<Node>, key: u32, s: ref<read, LifetimeDomain>) -> u32 {
  let r = ref_from_ptr(read, tail, s);
  let last = read(r@prev);
  match last { None => { u32(0) }, Some(l) => { insert_after(l, key, s) } }
}
fn list_find(head: ptr<Node>, tail: ptr<Node>, key: u32, s: ref<read, LifetimeDomain>) -> Option<ptr<Node>> {
  let r = ref_from_ptr(read, head, s);
  let first = read(r@next);
  loop (cur = first) { match cur { None => { break Option<ptr<Node>>::None; }, Some(p) => {
    if (b2480_same(p, tail)) { break Option<ptr<Node>>::None; } else {
      let rp = ref_from_ptr(read, p, s); let k = read(rp@key); let n = read(rp@next);
      if (k == key) { break Option<ptr<Node>>::Some(p); } else { continue(n); } } } } }
}
fn list_remove(head: ptr<Node>, tail: ptr<Node>, x: ptr<Node>, s: ref<read, LifetimeDomain>) -> u32 {
  if (b2480_same(x, head)) { u32(0) } else { if (b2480_same(x, tail)) { u32(0) } else { remove_node(x, s); u32(1) } }
}
fn list_remove_all(head: ptr<Node>, tail: ptr<Node>, key: u32, s: ref<read, LifetimeDomain>) -> u32 {
  let r = ref_from_ptr(read, head, s);
  let first = read(r@next);
  loop (cur = first, n = u32(0)) { match cur { None => { break n; }, Some(x) => {
    if (b2480_same(x, tail)) { break n; } else {
      let rx = ref_from_ptr(read, x, s); let k = read(rx@key); let nx = read(rx@next);
      if (k == key) {
        if (b2480_same(nx, x)) { break n; } else {
          let ok = list_remove(head, tail, x, s);
          if (n < u32(1000000000)) { continue(nx, n + u32(1)); } else { break n; } } }
      else { continue(nx, n); } } } } }
}
fn list_clear(head: ptr<Node>, tail: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit {
  loop (go = u32(1)) {
    let r = ref_from_ptr(read, head, s); let first = read(r@next);
    match first { None => { break unit; }, Some(x) => {
      let ok = list_remove(head, tail, x, s); if (ok == u32(1)) { continue(ok); } else { break unit; } } } }
}
fn print_list(head: ptr<Node>, tail: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit {
  b2480_out(u32(1112));
  let r = ref_from_ptr(read, head, s); let first = read(r@next);
  loop (c = first) { match c { None => { break unit; }, Some(p) => { if (b2480_same(p, tail)) { break unit; } else {
    let q = ref_from_ptr(read, p, s); let k = read(q@key); let n = read(q@next); b2480_out(k); continue(n); } } } };
  b2480_out(u32(1124));
  let t = ref_from_ptr(read, tail, s); let last = read(t@prev);
  loop (c = last) { match c { None => { break unit; }, Some(p) => { if (b2480_same(p, head)) { break unit; } else {
    let q = ref_from_ptr(read, p, s); let k = read(q@key); let n = read(q@prev); b2480_out(k); continue(n); } } } };
  b2480_out(u32(1010));
}
fn list_count(head: ptr<Node>, tail: ptr<Node>, key: u32, s: ref<read, LifetimeDomain>) -> u32 {
  let r = ref_from_ptr(read, head, s); let first = read(r@next);
  loop (c = first, n = u32(0)) { match c { None => { break n; }, Some(p) => { if (b2480_same(p, tail)) { break n; } else {
    let q = ref_from_ptr(read, p, s); let k = read(q@key); let nx = read(q@next);
    if (k == key) { if (n < u32(1000000000)) { continue(nx, n + u32(1)); } else { break n; } } else { continue(nx, n); } } } } }
}
fn move_last(tail: ptr<Node>, x: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit {
  let rx = ref_from_ptr(read, x, s); let n = read(rx@next); let p = read(rx@prev);
  match p { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@next, n); } };
  match n { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@prev, p); } };
  let rt = ref_from_ptr(write, tail, s); let l = read(rt@prev);
  let wx = ref_from_ptr(write, x, s);
  store(wx@prev, l); store(wx@next, Option<ptr<Node>>::Some(tail)); store(rt@prev, Option<ptr<Node>>::Some(x));
  match l { None => { unit }, Some(q) => { let w = ref_from_ptr(write, q, s); store(w@next, Option<ptr<Node>>::Some(x)); } };
}
fn serve(head: ptr<Node>, tail: ptr<Node>, s: ref<read, LifetimeDomain>) -> unit {
  loop (go = u32(1)) {
    let op = b2480_in();
    if (op == u32(0)) { break unit; } else {
    if (op == u32(97)) { let k = b2480_in(); let ok = list_append(tail, k, s); b2480_out(u32(1097)); b2480_out(ok); b2480_out(u32(1010)); } else {
    if (op == u32(100)) { let k = b2480_in(); let f = list_find(head, tail, k, s); b2480_out(u32(1100));
      match f { None => { b2480_out(u32(0)); }, Some(p) => { let ok = list_remove(head, tail, p, s); b2480_out(ok); } }; b2480_out(u32(1010)); } else {
    if (op == u32(114)) { let k = b2480_in(); let n = list_remove_all(head, tail, k, s); b2480_out(u32(1114)); b2480_out(n); b2480_out(u32(1010)); } else {
    if (op == u32(112)) { print_list(head, tail, s); } else {
    if (op == u32(110)) { let k = b2480_in(); let n = list_count(head, tail, k, s); b2480_out(u32(1110)); b2480_out(n); b2480_out(u32(1010)); } else {
    if (op == u32(109)) { let k = b2480_in(); let f = list_find(head, tail, k, s); match f { None => { unit }, Some(p) => { move_last(tail, p, s); } }; } else {
    if (op == u32(99)) { list_clear(head, tail, s); b2480_out(u32(1099)); b2480_out(u32(1010)); } else { unit } } } } } } };
    continue(go); } };
  list_clear(head, tail, s);
}
fn main() -> unit {
  let life = lifetime_domain();
  loan_read(life) { |s|
    match b2480_add(Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, key: u32(0) }, s) { None => { unit }, Some(head) => {
      let ok = insert_after(head, u32(0), s);
      let r = ref_from_ptr(read, head, s); let t = read(r@next);
      match t { None => { remove_node(head, s); }, Some(tail) => {
        serve(head, tail, s);
        if (b2480_same(tail, head)) { remove_node(head, s); } else { remove_node(head, s); remove_node(tail, s); } } } } } };
  finalize_domain(life);
}
