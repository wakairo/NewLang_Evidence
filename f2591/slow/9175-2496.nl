fn f(s: span<write,u8>, n: usize, m: usize) -> usize {
    loop (i_1 = usize(0)) {
        if (i_1 > m) { return len(s); } else { unit };
        let t_3 = n;
        let r_4 = loop (i_5 = t_3, c_6 = i_1) {
            if (i_5 == len(s)) { break c_6; } else { unit };
            let t_7 = i_1;
            let r_8 = loop (i_9 = i_1, c_10 = i_5) {
                if (i_9 == t_3) { break usize(2); } else { unit };
                if (c_10 > c_6) { return n; } else { unit };
                continue(i_9 + usize(1), if (i_1 != usize(1)) { i_5 } else { c_10 });
            };
            if (i_1 < r_8) { break t_3; } else { unit };
            continue(i_5 + usize(1), c_6);
        };
        continue(i_1 + usize(1));
    }
}
