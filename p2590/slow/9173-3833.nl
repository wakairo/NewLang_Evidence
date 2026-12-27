fn f(s: span<write,u8>, n: usize, m: usize) -> usize {
    loop (i_1 = usize(0), c_2 = len(s)) {
        if (i_1 >= m) { return n; } else { unit };
        if (n <= i_1) { return n; } else { unit };
        if (n < len(s)) { store(element(s, n), u8(7)); } else { unit };
        let r_3 = loop (i_4 = len(s), c_5 = c_2) {
            if (i_4 == usize(0)) { break i_1; } else { unit };
            let t_6 = i_4 - usize(1);
            let r_7 = loop (i_8 = c_2) {
                if (i_8 == usize(0)) { break i_8; } else { unit };
                let t_10 = i_8 - usize(1);
                let t_11 = m;
                if (m >= t_6) { break usize(0); } else { unit };
                continue(t_10);
            };
            store(element(s, r_7), u8(7));
            continue(t_6, c_2);
        };
        if (m <= i_1) { return r_3; } else { unit };
        continue(i_1 + usize(1), i_1);
    }
}
