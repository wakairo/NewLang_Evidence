export(c) fn strip_prefix(cstr cwd: Option<span<read,u8>>, cstr path: Option<span<read,u8>>) -> usize {
    match cwd {
        None => { usize(0) },
        Some(c) => { match path {
            None => { usize(0) },
            Some(p) => {
                if (len(c) < len(p)) {
                    loop (i = usize(0)) {
                        if (i < len(c)) {
                            if (i < len(p)) {
                                if (read(element(c, i)) == read(element(p, i))) { continue(i + usize(1)); } else { break usize(0); }
                            } else { break usize(0); }
                        } else {
                            if (len(c) < len(p)) { if (read(element(p, len(c))) == u8(47)) { break len(c) + usize(1); } else { break usize(0); } } else { break usize(0); }
                        }
                    }
                } else { usize(0) }
            },
        } },
    }
}
