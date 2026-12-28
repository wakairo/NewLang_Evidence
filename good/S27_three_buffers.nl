struct Buffers { input: HeapArray<u8>, table: HeapArray<u32>, output: HeapArray<u16> }

fn acquire(input: usize, table: usize, output: usize) -> Option<Buffers> {
    match try_heap_array<u8>(input) {
        None => { Option<Buffers>::None },
        Some(a) => {
            match try_heap_array<u32>(table) {
                None => { release_heap(a); Option<Buffers>::None },
                Some(b) => {
                    match try_heap_array<u16>(output) {
                        None => { release_heap(b); release_heap(a); Option<Buffers>::None },
                        Some(c) => { Option<Buffers>::Some(Buffers { input: a, table: b, output: c }) },
                    }
                },
            }
        },
    }
}

fn tally(b: ref<write,Buffers>) -> u32 {
    let input = array_span(b@input);
    let table = array_span(b@table);
    loop (i = usize(0)) {
        if (i < len(input)) {
            let kind = i % usize(4);
            if (kind < len(table)) {
                let old = read(element(table, kind));
                if (old < u32(1000)) { store(element(table, kind), old + u32(1)); } else { };
            } else { };
            continue(i + usize(1));
        } else { break unit; }
    };
    if (len(table) > usize(1)) { read(element(table, usize(1))) } else { u32(0) }
}

fn work(input: usize, table: usize, output: usize) -> u32 {
    match acquire(input, table, output) {
        None => { u32(9999) },
        Some(buffers) => {
            let answer = loan_write(buffers) { |w| tally(w) };
            let Buffers { input: a, table: b, output: c } = buffers;
            release_heap(a);
            release_heap(b);
            release_heap(c);
            answer
        },
    }
}

fn main() -> unit {
    let huge = usize(9223372036854775807);
    let ok = work(usize(10), usize(4), usize(2));
    assert(ok == u32(3));
    let first = work(usize(18446744073709551615), usize(4), usize(2));
    let second = work(usize(10), huge, usize(2));
    let third = work(usize(10), usize(4), huge);
    assert(first == u32(9999) && second == u32(9999) && third == u32(9999));
}
