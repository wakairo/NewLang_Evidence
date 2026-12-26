struct Field { start: usize, count: usize }

fn next_field(s: span<read,u8>, start: usize, sep: u8) -> Field {
    let n = len(s);
    let count = loop (i = start, k = usize(0)) {
        if (i < n) {
            if (read(element(s, i)) == sep) {
                break k;
            } else {
                assert(k < n);
                continue(i + usize(1), k + usize(1));
            }
        } else {
            break k;
        }
    };
    Field { start: start, count: count }
}

fn digit_sum(s: span<read,u8>, f: Field) -> m32 {
    let Field { start, count } = f;
    let n = len(s);
    if (start <= n) {
        let room = n - start;
        if (count <= room) {
            let part = subspan(s, start, count);
            loop (i = usize(0), acc = m32(0)) {
                if (i < len(part)) {
                    let c = read(element(part, i));
                    if (c >= u8(48) && c <= u8(57)) {
                        continue(i + usize(1), acc + m32(c - u8(48)));
                    } else {
                        continue(i + usize(1), acc);
                    }
                } else {
                    break acc;
                }
            }
        } else {
            m32(0)
        }
    } else {
        m32(0)
    }
}
fn main() -> unit {
    let line = Array<u8,6>{u8(49), u8(57), u8(44), u8(44), u8(120), u8(55)};
    let f0 = loan_read(line) { |r| next_field(array_span(r), usize(0), u8(44)) };
    let s0 = f0@start;
    let c0 = f0@count;
    assert(s0 == usize(0));
    assert(c0 == usize(2));
    let f1 = loan_read(line) { |r| next_field(array_span(r), usize(3), u8(44)) };
    let s1 = f1@start;
    let c1 = f1@count;
    assert(s1 == usize(3));
    assert(c1 == usize(0));
    let f2 = loan_read(line) { |r| next_field(array_span(r), usize(4), u8(44)) };
    let s2 = f2@start;
    let c2 = f2@count;
    assert(s2 == usize(4));
    assert(c2 == usize(2));
    let f3 = loan_read(line) { |r| next_field(array_span(r), usize(6), u8(44)) };
    let s3 = f3@start;
    let c3 = f3@count;
    assert(s3 == usize(6));
    assert(c3 == usize(0));
    let t = loan_read(line) { |r| digit_sum(array_span(r), f0) };
    assert(t == m32(10));
    let u = loan_read(line) { |r| digit_sum(array_span(r), f2) };
    assert(u == m32(7));
    unit
}
