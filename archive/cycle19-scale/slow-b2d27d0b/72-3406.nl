fn f(s: span<write,u8>, n: usize, m: usize) -> usize {
    loop (i_1 = usize(0), c_2 = n) {
        if (i_1 > len(s)) { return n; } else { unit };
        let r_3 = loop (i_4 = usize(0), c_5 = i_1) {
            if (i_4 == n) { break i_4; } else { unit };
            if (c_2 != i_4) { return usize(2); } else { unit };
            let r_6 = loop (i_7 = m) {
                if (i_7 >= c_5) { break usize(2); } else { unit };
                if (c_2 < len(s)) { store(element(s, c_2), read(element(s, c_2))); } else { unit };
                if (i_7 == i_1) { break c_5; } else { unit };
                continue(i_7 + usize(1));
            };
            if (m != r_6) { break r_6; } else { unit };
            continue(i_4 + usize(1), c_5);
        };
        if (i_1 > r_3) { return n; } else { unit };
        continue(i_1 + usize(1), n);
    }
}
