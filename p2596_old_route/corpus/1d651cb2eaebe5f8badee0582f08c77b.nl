struct Node { next: Option<ptr<Node>>, payload: u8, }
fn choose(s: span<read,u8>, first: OneBacking, second: OneBacking) -> OneBacking { if (len(s) == usize(3)) { let last = loop (p = usize(1), left = len(s), e = u8(0)) { if (left > usize(0)) { continue(p + usize(1), left - usize(1), read(element(s, p))); } else { break e; } }; if (last == u8(3)) { unit } else { unit }; let OneBacking { allocation, raw } = second; deallocate(allocation, raw); return first; } else { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); return second; } }
fn step(s: span<read,u8>) -> unit {
    match try_allocate_one<Node>() { None => { unit }, Some(first) => { match try_allocate_one<Node>() {
        None => { let OneBacking { allocation, raw } = first; deallocate(allocation, raw); unit },
        Some(second) => { let picked = choose(s, first, second); let OneBacking { allocation, raw } = picked; deallocate(allocation, raw); unit }, } }, }
}
fn main() -> unit { let a = Array<u8,3>{u8(1), u8(7), u8(3)}; loan_read(a) { |x| step(array_span(x)) }; loan_read(a) { |x| step(subspan(array_span(x), usize(0), usize(1))) }; unit }
