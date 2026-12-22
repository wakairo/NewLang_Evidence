fn run(w: ref<write,u8>) -> bool {
    match try_allocate_one<u8>() { None => { let o = replace(w, u8(3)); false }, Some(g) => {
        let OneBacking { allocation, raw } = g; deallocate(allocation, raw); let o = replace(w, u8(9)); true }, }
}
fn main() -> unit { let a = u8(3); let ok = loan_write(a) { |w| run(w) }; if (ok) { assert(a == u8(9)); } else { assert(a == u8(3)); }; unit }
