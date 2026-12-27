// The people of each department with all the departments below it.
// parents holds the number of the department above, or 4294967295 at the top.
fn total(parents: span<read,u32>, people: span<read,u32>, which: usize) -> u64 {
    if (which >= len(people)) { return u64(0); } else { unit };
    loop (i = usize(0), sum = u64(read(element(people, which)))) {
        if (i >= len(parents)) { return sum; } else { unit };
        let parent = usize(read(element(parents, i)));
        if (parent != which) { continue(i + usize(1), sum); } else { unit };
        let part = total(parents, people, i);
        // Too many to count: stay at the largest number.
        if (part > { u64(18446744073709551615) - sum }) { return u64(18446744073709551615); } else { unit };
        continue(i + usize(1), sum + part);
    }
}
export(c) fn totals(nonnull parents: span<read,u32>, nonnull people: span<read,u32>, nonnull out: span<write,u64>) -> unit {
    loop (i = usize(0)) {
        if (i >= len(out)) { return unit; } else { unit };
        store(element(out, i), total(parents, people, i));
        continue(i + usize(1));
    }
}
