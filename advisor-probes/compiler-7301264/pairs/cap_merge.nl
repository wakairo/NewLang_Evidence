// Merge two sorted arrays.
export(c) fn merge(nonnull a: span<read,u32>, nonnull b: span<read,u32>, nonnull out: span<write,u32>) -> bool {
    if (len(out) > usize(9223372036854775807)) { return false; } else { unit };
    if (len(a) > len(out)) { return false; } else { unit };
    if (len(b) != len(out) - len(a)) { return false; } else { unit };
    loop (i = usize(0), j = usize(0)) {
        if (i == len(a) && j == len(b)) { break true; } else { unit };
        let left = if (i == len(a)) { false } else { if (j == len(b)) { true } else { read(element(a, i)) <= read(element(b, j)) } };
        if (left) {
            store(element(out, i + j), read(element(a, i)));
            continue(i + usize(1), j);
        } else {
            store(element(out, i + j), read(element(b, j)));
            continue(i, j + usize(1));
        }
    }
}
fn main() -> unit { unit }
