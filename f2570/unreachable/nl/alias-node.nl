struct Node { next: Option<ptr<Node>>, payload: u8 }
fn f(a: ref<write,Node>, b: ref<write,Node>) -> u8 {
    store(a@payload, u8(1)); store(b@payload, u8(9)); let k = read(a@payload);
    if (k == u8(9)) { u8(99) } else { u8(1) }
}
fn main() -> unit { let n = Node { next: Option<ptr<Node>>::None, payload: u8(1) }; let r = loan_write(n) { |p| f(p, p) }; assert(r < u8(200)) }
