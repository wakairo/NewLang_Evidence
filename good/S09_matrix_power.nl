fn cell(m: ref<read,Array<u64,9>>, row: usize, col: usize) -> u64 {
    let cells = array_span(m);
    if (row < usize(3) && col < usize(3)) {
        read(element(cells, row * usize(3) + col))
    } else { u64(0) }
}

fn dot(a: ref<read,Array<u64,9>>, b: ref<read,Array<u64,9>>, row: usize, col: usize, modulus: u64) -> u64 {
    if (modulus == u64(0) || modulus > u64(1000000007)) { return u64(0); } else { };
    loop (k = usize(0), sum = u64(0)) {
        if (k < usize(3)) {
            let x = cell(a, row, k) % modulus;
            let y = cell(b, k, col) % modulus;
            continue(k + usize(1), { sum % modulus + x * y } % modulus);
        } else { break sum; }
    }
}

fn product(a: Array<u64,9>, b: Array<u64,9>, modulus: u64) -> Array<u64,9> {
    let out = Array<u64,9>{u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0), u64(0)};
    loan_read(a) { |ra|
        loan_read(b) { |rb|
            loan_write(out) { |w|
                let cells = array_span(w);
                loop (i = usize(0)) {
                    if (i < len(cells)) {
                        store(element(cells, i), dot(ra, rb, i / usize(3), i % usize(3), modulus));
                        continue(i + usize(1));
                    } else { break unit; }
                }
            }
        }
    };
    out
}

fn power(base: Array<u64,9>, exponent: u32, modulus: u64) -> Array<u64,9> {
    let identity = Array<u64,9>{u64(1), u64(0), u64(0), u64(0), u64(1), u64(0), u64(0), u64(0), u64(1)};
    loop (result = identity, square = base, left = exponent) {
        if (left == u32(0)) { break result; } else {
            let next = if (left % u32(2) == u32(1)) { product(result, square, modulus) } else { result };
            continue(next, product(square, square, modulus), left / u32(2));
        }
    }
}

fn main() -> unit {
    let tribonacci = Array<u64,9>{u64(1), u64(1), u64(1), u64(1), u64(0), u64(0), u64(0), u64(1), u64(0)};
    let tenth = power(tribonacci, u32(10), u64(1000000007));
    let corner = loan_read(tenth) { |r| cell(r, usize(0), usize(0)) };
    assert(corner == u64(274));
    let side = loan_read(tenth) { |r| cell(r, usize(2), usize(0)) };
    assert(side == u64(81));
    let start = power(tribonacci, u32(0), u64(1000000007));
    let diagonal = loan_read(start) { |r| cell(r, usize(1), usize(1)) };
    assert(diagonal == u64(1));
}
