struct Node { next: Option<ptr<Node>>, payload: u8, }
fn main() -> unit {
    let head = Node{next:Option<ptr<Node>>::None,payload:u8(1)};
    loop (i = usize(0)) { if (i < usize(3)) {
        let seen = head@next;
        match seen { None => { unit }, Some(p) => { loan_read_ptr(p) { |r| unit } }, };
        let t = Node{next:Option<ptr<Node>>::None,payload:u8(2)};
        let tp = loan_read(t) { |r| ptr_from_ref(r) };
        let old = loan_write(head@next) { |w| replace(w,Option<ptr<Node>>::Some(tp)) };
        continue(i + usize(1));
    } else { break unit; } };
    unit
}
