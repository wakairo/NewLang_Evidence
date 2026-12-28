fn partition(values: span<write,u32>) -> usize {
    let n = len(values);
    if (n == usize(0)) { return usize(0); } else { };
    let last = n - usize(1);
    let pivot = read(element(values, last));
    loop (i = usize(0), store_at = usize(0)) {
        assert(store_at <= i);
        if (i < last) {
            if (read(element(values, i)) < pivot) {
                swap(element(values, i), element(values, store_at));
                continue(i + usize(1), store_at + usize(1));
            } else { continue(i + usize(1), store_at); }
        } else {
            assert(store_at <= last);
            swap(element(values, store_at), element(values, last));
            break store_at;
        }
    }
}

fn quick_sort(values: span<write,u32>) -> unit {
    let n = len(values);
    if (n > usize(1)) {
        let middle = partition(values);
        assert(middle < n);
        quick_sort(subspan(values, usize(0), middle));
        let after = middle + usize(1);
        quick_sort(subspan(values, after, n - after));
    } else { }
}

fn at(values: span<read,u32>, i: usize) -> u32 {
    if (i < len(values)) { read(element(values, i)) } else { u32(0) }
}

fn main() -> unit {
    let data = Array<u32,9>{u32(44), u32(7), u32(19), u32(7), u32(100), u32(3), u32(58), u32(21), u32(30)};
    loan_write(data) { |w| quick_sort(array_span(w)) };
    let first = loan_read(data) { |r| at(array_span(r), usize(0)) };
    let second = loan_read(data) { |r| at(array_span(r), usize(1)) };
    let third = loan_read(data) { |r| at(array_span(r), usize(2)) };
    let middle = loan_read(data) { |r| at(array_span(r), usize(4)) };
    let last = loan_read(data) { |r| at(array_span(r), usize(8)) };
    assert(first == u32(3) && second == u32(7) && third == u32(7));
    assert(middle == u32(21) && last == u32(100));
}
