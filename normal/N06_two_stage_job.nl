struct Job { input: HeapArray<u8>, output: HeapArray<u16> }
sum Opened { Ready(Job), NoMemory(usize), TooBig(usize), }
fn load(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| copy_elements(array_span(w), s) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn open(s: span<read,u8>, limit: u8) -> Opened {
    let input = match load(s) {
        None => { return Opened::NoMemory(usize(1)); },
        Some(d) => { d },
    };
    let output = match try_heap_array<u16>(len(s)) {
        None => {
            release_heap(input);
            return Opened::NoMemory(usize(2));
        },
        Some(d) => { d },
    };
    loop (i = usize(0)) {
        if (i < len(s)) {
            let v = read(element(s, i));
            if (v > limit) {
                release_heap(input);
                release_heap(output);
                return Opened::TooBig(i);
            } else {
                loan_write(output) { |w|
                    let out = array_span(w);
                    if (i < len(out)) { store(element(out, i), u16(v) * u16(3)) } else { unit }
                };
                continue(i + usize(1));
            }
        } else { return Opened::Ready(Job { input: input, output: output }); }
    }
}
fn last(j: ref<read,Job>) -> usize {
    let a = array_span(j@input);
    let b = array_span(j@output);
    let n = len(a);
    if (n > usize(0) && n == len(b)) {
        let k = n - usize(1);
        usize(read(element(a, k))) + usize(read(element(b, k)))
    } else { usize(0) }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match open(s, x) {
        NoMemory(stage) => { add_cap(usize(4000), stage) },
        TooBig(at) => { add_cap(usize(80000), at) },
        Ready(j) => {
            let r = loan_read(j) { |q| last(q) };
            let Job { input, output } = j;
            release_heap(input);
            release_heap(output);
            r
        },
    }
}
