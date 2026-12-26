struct Dyn { buf: HeapArray<u8>, used: usize }
sum Step { Fail, Next(Dyn), }
fn push(d: Dyn, c: u8) -> Step { Step::Next(d) }
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
        let s = loop (i = usize(0), d = Dyn { buf: a, used: usize(0) }) { if (i < usize(3)) { match push(d, u8(1)) { Fail => { break Step::Fail; }, Next(e) => { continue(i + usize(1), e); }, } } else { break Step::Next(d); } };
        match s { Fail => { unit }, Next(d) => { let Dyn { buf, used } = d; release_heap(buf) }, } }, }
}
