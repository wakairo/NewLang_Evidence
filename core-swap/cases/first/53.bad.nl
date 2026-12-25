struct Member { type_info: usize, i: usize, a: usize, b: i8, c: i8, ending: u8 }
struct Out { type_info: usize }
fn tuple_get_item(members: span<read,Member>, item: usize, out: ref<write,Out>) -> bool {
    if (item == len(members)) { return false; } else { unit };
    let m = read(element(members, item));
    let Member { type_info, i, a, b, c, ending } = m;
    store(out@type_info, type_info);
    true
}
fn main() -> unit {
    let m = Member { type_info: usize(0), i: usize(0), a: usize(0), b: i8(0), c: i8(0), ending: u8(0) };
    let ms = Array<Member,1>{m};
    let o = Out { type_info: usize(0) };
    let r = loan_read(ms) { |x| loan_write(o) { |y| tuple_get_item(array_span(x), usize(0), y) } };
    unit
}
