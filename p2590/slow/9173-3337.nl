fn f(s: span<write,u8>, n: usize, m: usize) -> usize {
    loop (i_1 = usize(0)) {
        if (i_1 >= len(s)) { return n; } else { unit };
        let t_3 = n;
        if (n < len(s)) { store(element(s, n), u8(7)); } else { unit };
        let r_4 = loop (i_5 = m, c_6 = m) {
            if (i_5 >= len(s)) { break usize(2); } else { unit };
            store(element(s, i_5), read(element(s, i_5)));
            let r_7 = loop (i_8 = m, c_9 = t_3) {
                if (i_8 == i_1) { break i_5; } else { unit };
                if (i_5 < m) { break len(s); } else { unit };
                continue(i_8 + usize(1), if (c_9 <= i_1) { i_8 } else { c_9 });
            };
            continue(i_5 + usize(1), n);
        };
        continue(i_1 + usize(1));
    }
}
