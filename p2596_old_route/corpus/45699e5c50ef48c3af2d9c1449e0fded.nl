struct Node { next: Option<ptr<Node>>, payload: u8 }
struct Pair { a: u8, b: usize }
fn payload(n: ref<read, Node>) -> u8 { read(n@payload) }
fn get(p: ptr<Node>) -> u8 { loan_read_ptr(p) { |r| read(r@payload) } }
fn main() -> unit {
    let tail = Node { next: Option<ptr<Node>>::None, payload: u8(7) };
    let p = loan_read(tail) { |r| ptr_from_ref(r) };
    let x = get(p);
    unit
}
