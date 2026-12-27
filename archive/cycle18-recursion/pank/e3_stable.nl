// Sorts records by group, then by rank; equal ones keep their order.
struct Record { group: i32, rank: i32, id: i32 }

fn before(a: Record, b: Record) -> bool {
    if (a@group != b@group) { return a@group < b@group; } else { unit };
    a@rank < b@rank
}
fn merge(a: span<write,Record>, half: usize, spare: span<write,Record>) -> unit {
    loop (i = usize(0), j = half, k = usize(0)) {
        if (k >= len(a) || k >= len(spare)) { break unit; } else { unit };
        let left = i < half && i < len(a);
        let right = j < len(a);
        let take_right = if (right) {
            if (left) { before(read(element(a, j)), read(element(a, i))) } else { true }
        } else { false };
        if (take_right) {
            store(element(spare, k), read(element(a, j)));
            continue(i, j + usize(1), k + usize(1));
        } else { unit };
        if (i >= len(a)) { break unit; } else { unit };
        store(element(spare, k), read(element(a, i)));
        continue(i + usize(1), j, k + usize(1));
    };
    loop (k = usize(0)) {
        if (k >= len(a) || k >= len(spare)) { return unit; } else { unit };
        store(element(a, k), read(element(spare, k)));
        continue(k + usize(1));
    }
}
fn merge_sort(a: span<write,Record>, spare: span<write,Record>) -> unit {
    if (len(a) < usize(2)) { return unit; } else { unit };
    let half = len(a) / usize(2);
    merge_sort(subspan(a, usize(0), half), spare);
    merge_sort(subspan(a, half, len(a) - half), spare);
    merge(a, half, spare)
}

// Three numbers for each record: group, rank, id.
export(c) fn sort_records(nonnull numbers: span<write,i32>) -> bool {
    let count = len(numbers) / usize(3);
    match try_heap_array<Record>(count) {
        None => { false },
        Some(records) => {
            match try_heap_array<Record>(count) {
                None => { release_heap(records); false },
                Some(spares) => {
                    loan_write(records) { |r|
                        loan_write(spares) { |s|
                            let a = array_span(r);
                            loop (i = usize(0), at = usize(0)) {
                                if (i >= len(a) || len(numbers) < usize(3)) { break unit; } else { unit };
                                if (at > { len(numbers) - usize(3) }) { break unit; } else { unit };
                                store(element(a, i), Record { group: read(element(numbers, at)), rank: read(element(numbers, at + usize(1))), id: read(element(numbers, at + usize(2))) });
                                continue(i + usize(1), at + usize(3));
                            };
                            merge_sort(a, array_span(s));
                            loop (i = usize(0), at = usize(0)) {
                                if (i >= len(a) || len(numbers) < usize(3)) { break unit; } else { unit };
                                if (at > { len(numbers) - usize(3) }) { break unit; } else { unit };
                                let x = read(element(a, i));
                                store(element(numbers, at), x@group);
                                store(element(numbers, at + usize(1)), x@rank);
                                store(element(numbers, at + usize(2)), x@id);
                                continue(i + usize(1), at + usize(3));
                            };
                        }
                    };
                    release_heap(spares);
                    release_heap(records);
                    true
                },
            }
        },
    }
}
