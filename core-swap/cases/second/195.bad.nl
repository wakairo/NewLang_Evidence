fn store_in(dir: span<read,u8>) -> usize { len(dir) }
fn reply(gitdir: Option<span<read,u8>>) -> bool {
    store_in(gitdir);
    true
}
fn main() -> unit {
    let a = Array<u8,2>{u8(46), u8(103)};
    let r = loan_read(a) { |x| reply(Option<span<read,u8>>::Some(array_span(x))) };
    unit
}
