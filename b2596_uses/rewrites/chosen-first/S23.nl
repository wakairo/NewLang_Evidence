fn consider(best: span<write,u32>, item: Item) -> unit {
    let Item { weight, price } = item;
    let n = len(best);
    if (weight >= n) { return unit; } else { };
    let top = n - weight;
    loop (left = top) {
        if (left == usize(0) || left > top) { return unit; } else { };
        let from = left - usize(1);
        let with_item = add_price(read(element(best, from)), price);
        let place = element(best, from + weight);
        if (with_item > read(place)) { store(place, with_item) } else { };
        continue(from);
    }
}
fn best_price(items: span<read,Item>, limit: usize) -> Option<u32> {
    if (limit > usize(999999)) { return Option<u32>::None; } else { };
    let best = match try_heap_array<u32>(limit + usize(1)) { None => { return Option<u32>::None; }, Some(x) => { x }, };
    let answer = loan_write(best) { |w|
        let cells = array_span(w);
        consider_all(cells, items);
        if (len(cells) == usize(0)) { u32(0) } else { read(element(cells, len(cells) - usize(1))) }
    };
    release_heap(best);
    Option<u32>::Some(answer)
}
