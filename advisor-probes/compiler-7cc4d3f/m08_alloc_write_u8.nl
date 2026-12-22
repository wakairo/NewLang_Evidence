fn run(w: ref<write,u8>) -> u8 {
    match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => {
        let OneBacking { allocation, raw } = g; deallocate(allocation, raw); let o = replace(w, u8(9)); u8(1) }, }
}
fn main() -> unit { let a = u8(3); let ok = loan_write(a) { |w| run(w) }; unit }
