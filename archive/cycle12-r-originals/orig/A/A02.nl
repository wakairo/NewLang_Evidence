export(c) fn cap_samples(nonnull samples: span<write,i16>, limit: i16) -> usize {
    loop (i = usize(0), changed = usize(0)) {
        if (i < len(samples)) {
            if (read(element(samples, i)) > limit) {
                store(element(samples, i), limit);
                if (changed < len(samples)) {
                    continue(i + usize(1), changed + usize(1));
                } else { return changed; }
            } else { continue(i + usize(1), changed); }
        } else { return changed; }
    }
}

export(c) fn count_above(nonnull samples: span<read,i16>, limit: i16) -> usize {
    loop (i = usize(0), found = usize(0)) {
        if (i < len(samples)) {
            if (read(element(samples, i)) > limit) {
                if (found < len(samples)) {
                    continue(i + usize(1), found + usize(1));
                } else { return found; }
            } else { continue(i + usize(1), found); }
        } else { return found; }
    }
}
