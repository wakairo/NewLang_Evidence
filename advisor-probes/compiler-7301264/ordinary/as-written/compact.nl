// Remove what repeats from a sorted array, in place; returns the new length.
export(c) fn unique(nonnull a: span<write,u32>) -> usize {
    if (len(a) == usize(0)) { return usize(0); } else { unit };
    loop (i = usize(1), kept = usize(1)) {
        if (i == len(a)) { break kept; } else { unit };
        let x = read(element(a, i));
        if (x == read(element(a, kept - usize(1)))) { continue(i + usize(1), kept); } else { unit };
        store(element(a, kept), x);
        continue(i + usize(1), kept + usize(1));
    }
}
fn main() -> unit { unit }
