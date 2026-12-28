fn f(s: span<write,u8>, n: usize, m: usize) -> usize {
    loop (i_1 = usize(0)) {
        if (i_1 >= n) { return m; } else { unit };
        if (m < len(s)) { store(element(s, m), u8(7)); } else { unit };
        if (i_1 < len(s)) { store(element(s, i_1), read(element(s, i_1))); } else { unit };
        let r_3 = loop (i_4 = usize(0)) {
            if (i_4 >= m) { break i_4; } else { unit };
            let t_6 = i_4;
            let t_7 = usize(2) - usize(1);
            let r_8 = loop (i_9 = t_6, c_10 = t_6) {
                if (i_9 >= len(s)) { break i_9; } else { unit };
                if (i_1 <= len(s)) { break usize(2); } else { unit };
                continue(i_9 + usize(1), c_10 + usize(1));
            };
            continue(i_4 + usize(1));
        };
        if (n < n) { return m; } else { unit };
        continue(i_1 + usize(1));
    }
}
