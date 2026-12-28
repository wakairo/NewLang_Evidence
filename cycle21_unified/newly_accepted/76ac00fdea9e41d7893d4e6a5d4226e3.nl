struct Node { payload: u8, }
fn choose(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking { if (keep) { let OneBacking { allocation, raw } = second; deallocate(allocation, raw); return first; } else { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); return second; } }
fn step(v: u8) -> unit {
    match try_allocate_one<Node>() { None => { unit }, Some(first) => {
        match try_allocate_one<Node>() { None => { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); unit }, Some(second) => { let picked = choose(v == u8(7), first, second); let OneBacking { allocation, raw } = picked; deallocate(allocation, raw); unit }, } }, }
}
fn over(s: span<read,u8>, n: usize) -> usize { if (n <= len(s)) {
    loop (p = usize(0), left = n) { if (left > usize(0)) { step(read(element(s, p)));
        continue(p + usize(1), left - usize(1)); } else { break p; } }
} else { usize(99) } }
fn main() -> unit { let a = Array<u8,3>{u8(1), u8(7), u8(3)}; let k = loan_read(a) { |x| over(array_span(x), usize(2)) }; assert(k == usize(2)); unit }
