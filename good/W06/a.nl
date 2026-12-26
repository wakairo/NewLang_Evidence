extern(c, struct src) type Source;
unchecked extern(c, src_read) fn fetch(s: ref<write,Source>, into: span<write,byte>) -> usize;

struct Record { body: HeapArray<byte>, kind: u8 }
sum Loaded { Got(Record), End, Short(usize), Too_big(usize), No_memory(usize), }

fn load(s: ref<write,Source>, limit: usize) -> Loaded {
    let head = Array<byte,2>{byte(u8(0)), byte(u8(0))};
    let got = loan_write(head) { |w| fetch(s, array_span(w)) };
    if (got == usize(0)) { return Loaded::End; } else { };
    if (got != usize(2)) { return Loaded::Short(got); } else { };
    let kind = loan_read(head) { |r| u8(read(element(array_span(r), usize(0)))) };
    let size = loan_read(head) { |r| usize(u8(read(element(array_span(r), usize(1))))) };
    if (size > limit) { return Loaded::Too_big(size); } else { };
    let body = match try_heap_array<byte>(size) {
        None => { return Loaded::No_memory(size); },
        Some(b) => { b },
    };
    let n = loan_write(body) { |w| fetch(s, array_span(w)) };
    if (n != size) {
        release_heap(body);
        return Loaded::Short(n);
    } else { };
    Loaded::Got(Record { body: body, kind: kind })
}

fn weigh(r: Record) -> u32 {
    let kind = r@kind;
    let t = loan_read(r) { |q|
        let s = array_span(q@body);
        loop (i = usize(0), acc = u32(0)) {
            if (i < len(s) && acc < u32(1000000)) { continue(i + usize(1), acc + u32(u8(read(element(s, i))))); } else { break acc; }
        }
    };
    let Record { body, kind: k } = r;
    release_heap(body);
    if (t < u32(2000000)) { t * u32(kind) } else { u32(0) }
}

export(c) fn read_record(nonnull s: ref<write,Source>, limit: usize, nonnull weight: ref<write,u32>) -> i32 {
    match load(s, limit) {
        Got(r) => {
            store(weight, weigh(r));
            i32(0)
        },
        End => { i32(1) },
        Short(n) => { i32(-1) },
        Too_big(n) => { i32(-2) },
        No_memory(n) => { i32(-3) },
    }
}
