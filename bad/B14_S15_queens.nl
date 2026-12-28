fn is_safe(cols: span<read,usize>, row: usize, col: usize) -> bool {
    loop (r = usize(0)) {
        if (r < row && r < len(cols)) {
            let other = read(element(cols, r));
            let apart = row - r;
            let distance = if (other < col) { col - other } else { other - col };
            if (other == col || distance == apart) { break false; } else { continue(r + usize(1)); }
        } else { break true; }
    }
}

fn place(cols: span<write,usize>, row: usize, found: ref<write,u32>) -> unit {
    let n = len(cols);
    if (row <= n) {
        loop (col = usize(0)) {
            if (col < n) {
                if (is_safe(cols, row, col)) {
                    store(element(cols, row), col);
                    place(cols, row + usize(1), found);
                } else { };
                continue(col + usize(1));
            } else { break unit; }
        }
    } else {
        let so_far = read(found);
        assert(so_far < u32(4000000000));
        store(found, so_far + u32(1));
    }
}

fn count_queens(n: usize) -> Option<u32> {
    if (n > usize(12)) { return Option<u32>::None; } else { };
    match try_heap_array<usize>(n) {
        None => { Option<u32>::None },
        Some(cols) => {
            let found = u32(0);
            loan_write(cols) { |w|
                loan_write(found) { |f| place(array_span(w), usize(0), f) }
            };
            release_heap(cols);
            Option<u32>::Some(found)
        },
    }
}

fn value(count: Option<u32>) -> u32 {
    match count { None => { u32(4294967295) }, Some(n) => { n }, }
}

fn main() -> unit {
    let one = value(count_queens(usize(1)));
    let three = value(count_queens(usize(3)));
    let six = value(count_queens(usize(6)));
    let eight = value(count_queens(usize(8)));
    assert(one == u32(1));
    assert(three == u32(0));
    assert(six == u32(4));
    assert(eight == u32(92));
}
