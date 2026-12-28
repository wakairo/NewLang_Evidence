fn split(items: span<write,i32>) -> usize {
    let n = len(items);
    if (n < usize(2)) { return usize(0); } else { };
    let last = n - usize(1);
    let pivot = read(element(items, n / usize(2)));
    store(element(items, n / usize(2)), read(element(items, last)));
    store(element(items, last), pivot);
    loop (low = usize(0), high = last) {
        assert(low <= high && high <= last);
        if (low == high) {
            swap(element(items, high), element(items, last));
            return high;
        } else { };
        if (read(element(items, low)) < pivot) { continue(low + usize(1), high); } else { };
        swap(element(items, low), element(items, high - usize(1)));
        continue(low, high - usize(1));
    }
}
