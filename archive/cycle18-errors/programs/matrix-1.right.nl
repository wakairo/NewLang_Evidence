// Powers of a square matrix modulo a prime, for linear recurrences.
struct Square { cells: HeapArray<u64>, side: usize }

fn new_square(side: usize) -> Option<Square> {
    if (side > usize(1000)) { return Option<Square>::None; } else { unit };
    match try_heap_array<u64>(side * side) {
        None => { Option<Square>::None },
        Some(cells) => { Option<Square>::Some(Square { cells: cells, side: side }) },
    }
}
fn end_square(m: Square) -> unit {
    let Square { cells, side } = m;
    release_heap(cells)
}

fn at(m: ref<read,Square>, row: usize, column: usize) -> u64 {
    let side = read(m@side);
    let cells = array_span(m@cells);
    if (row >= side || column >= side || row > usize(1000) || side > usize(1000)) { return u64(0); } else { unit };
    let i = { row * side } + column;
    if (i < len(cells)) { read(element(cells, i)) } else { u64(0) }
}
fn set(m: ref<write,Square>, row: usize, column: usize, v: u64) -> unit {
    let side = read(m@side);
    let cells = array_span(m@cells);
    if (row >= side || column >= side || row > usize(1000) || side > usize(1000)) { return unit; } else { unit };
    let i = { row * side } + column;
    if (i < len(cells)) { store(element(cells, i), v); } else { unit }
}

fn cell(a: ref<read,Square>, b: ref<read,Square>, row: usize, column: usize, modulus: u64) -> u64 {
    if (modulus == u64(0) || modulus > u64(2147483647)) { return u64(0); } else { unit };
    let side = read(a@side);
    loop (k = usize(0), sum = u64(0)) {
        if (k >= side) { return sum; } else { unit };
        let x = at(a, row, k) % modulus;
        let y = at(b, k, column) % modulus;
        let product = { x * y } % modulus;
        continue(k + usize(1), { { sum % modulus } + product } % modulus);
    }
}
fn multiply_row(to: ref<write,Square>, a: ref<read,Square>, b: ref<read,Square>, row: usize, modulus: u64) -> unit {
    let side = read(a@side);
    loop (column = usize(0)) {
        if (column >= side) { return unit; } else { unit };
        set(to, row, column, cell(a, b, row, column, modulus));
        continue(column + usize(1));
    }
}

// to = a * b. to is another matrix than a and b.
fn multiply(to: ref<write,Square>, a: ref<read,Square>, b: ref<read,Square>, modulus: u64) -> unit {
    let side = read(a@side);
    if (modulus == u64(0) || modulus > u64(2147483647)) { return unit; } else { unit };
    loop (row = usize(0)) {
        if (row >= side) { return unit; } else { unit };
        multiply_row(to, a, b, row, modulus);
        continue(row + usize(1));
    }
}

fn copy_square(to: ref<write,Square>, from: ref<read,Square>) -> unit {
    let t = array_span(to@cells);
    let f = array_span(from@cells);
    if (len(t) == len(f)) { copy_elements(t, f); } else { unit }
}

// result = base ^ exponent; base and spare are used up.
fn power(result: ref<write,Square>, base: ref<write,Square>, spare: ref<write,Square>, exponent: u64, modulus: u64) -> unit {
    if (modulus == u64(0)) { return unit; } else { unit };
    let side = read(result@side);
    loop (i = usize(0)) {
        if (i < side) {
            set(result, i, i, u64(1) % modulus);
            continue(i + usize(1));
        } else { break unit; }
    };
    loop (left = exponent) {
        if (left == u64(0)) { return unit; } else { unit };
        if ({ left % u64(2) } == u64(1)) {
            multiply(spare, result, base, modulus);
            copy_square(result, spare);
        } else { unit };
        multiply(spare, base, base, modulus);
        copy_square(base, spare);
        continue(left / u64(2));
    }
}

// The n-th number of x(n) = c0 x(n-1) + c1 x(n-2) + ..., where start holds x(0), x(1), ...
// 2^64 - 1 stands for a wrong question or no memory.
export(c) fn recurrence(nonnull factors: span<read,u64>, nonnull start: span<read,u64>, n: u64, modulus: u64) -> u64 {
    let failed = u64(18446744073709551615);
    let side = len(factors);
    if (side == usize(0) || side != len(start) || modulus == u64(0) || modulus > u64(2147483647)) { return failed; } else { unit };
    let base = match new_square(side) { None => { return failed; }, Some(m) => { m }, };
    let result = match new_square(side) {
        None => { end_square(base); return failed; },
        Some(m) => { m },
    };
    let spare = match new_square(side) {
        None => { end_square(base); end_square(result); return failed; },
        Some(m) => { m },
    };
    let answer = loan_write(base) { |b|
        loop (i = usize(0)) {
            if (i >= side || i >= len(factors)) { break unit; } else { unit };
            // The numbers are held with the newest first.
            set(b, usize(0), i, read(element(factors, i)));
            set(b, i + usize(1), i, u64(1));
            continue(i + usize(1));
        };
        loan_write(result) { |r|
            loan_write(spare) { |s|
                power(r, b, s, n, modulus);
            };
            // The last row times the start gives x(n).
            let last = side - usize(1);
            loop (i = usize(0), sum = u64(0)) {
                if (i >= side || i >= len(start)) { break sum; } else { unit };
                let factor = at(r, last, last - i) % modulus;
                let x = read(element(start, i)) % modulus;
                let product = { factor * x } % modulus;
                continue(i + usize(1), { { sum % modulus } + product } % modulus);
            }
        }
    };
    end_square(spare);
    end_square(result);
    end_square(base);
    answer
}
