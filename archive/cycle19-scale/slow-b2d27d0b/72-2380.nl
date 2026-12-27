fn f(s: span<write,u8>, n: usize, m: usize) -> usize {
    loop (i_1 = usize(0), c_2 = n) {
        if (i_1 == len(s)) { return m; } else { unit };
        if (m < len(s)) { store(element(s, m), read(element(s, m))); } else { unit };
        let r_3 = loop (i_4 = len(s)) {
            if (i_4 <= usize(0)) { break i_1; } else { unit };
            let t_6 = i_4 - usize(1);
            let t_7 = i_1 + usize(1);
            let r_8 = loop (i_9 = usize(0), c_10 = usize(0)) {
                if (i_9 >= n) { break c_10; } else { unit };
                continue(i_9 + usize(1), c_10 + usize(1));
            };
            continue(t_6);
        };
        if (c_2 <= m) { return i_1; } else { unit };
        continue(i_1 + usize(1), c_2 / usize(2));
    }
}
