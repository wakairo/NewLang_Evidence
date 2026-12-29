struct Box { data: HeapArray<u8>, used: usize }
sum Made { Full(Box), Bare(HeapArray<u8>), Empty, }
fn mk(n: usize, k: bool) -> Made {
    match try_heap_array<u8>(n) {
        None => { Made::Empty },
        Some(a) => { if (k) { Made::Full(Box { data: a, used: n }) } else { Made::Bare(a) } },
    }
}
fn use_it(n: usize, k: bool) -> usize {
    match mk(n, k) {
        Empty => { usize(0) },
        Bare(a) => { let v = loan_read(a) { |r| let s = array_span(r); if (usize(3) < len(s)) { read(element(s, usize(3))) } else { u8(0) } }; release_heap(a); usize(1) },
        Full(b) => { let Box { data, used } = b; release_heap(data); used },
    }
}
fn main() -> unit { let r = use_it(usize(4), true); let q = use_it(usize(4), false); }
