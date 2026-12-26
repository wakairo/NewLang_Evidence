struct Dyn { buf: HeapArray<u8>, used: usize }
sum Step { Fail, Next(Dyn), }
fn free_dyn(d: Dyn) -> unit { let Dyn { buf, used } = d; release_heap(buf) }
fn grown(d: Dyn, want: usize) -> Step {
    let Dyn { buf, used } = d;
    let n = loan_read(buf) { |r| len(array_span(r)) };
    if (want <= n) { return Step::Next(Dyn { buf: buf, used: used }); } else { unit };
    if (want > usize(2048)) { release_heap(buf); return Step::Fail; } else { unit };
    let size = if (want < usize(32)) { usize(32) } else { usize(2048) };
    let more = match try_heap_array<u8>(size) { None => { release_heap(buf); return Step::Fail; }, Some(x) => { x }, };
    loan_write(more) { |w| loan_read(buf) { |r| let to = array_span(w); let from = array_span(r); let k = len(from);
        if (k <= len(to)) { copy_elements(subspan(to, usize(0), k), from) } else { unit } } };
    release_heap(buf);
    Step::Next(Dyn { buf: more, used: used })
}
fn main() -> unit {
    match try_heap_array<u8>(usize(1)) { None => { unit }, Some(a) => {
        match grown(Dyn { buf: a, used: usize(0) }, usize(3)) { Fail => { unit }, Next(d) => {
            match grown(d, usize(40)) { Fail => { unit }, Next(e) => { free_dyn(e) }, } }, } }, }
}
