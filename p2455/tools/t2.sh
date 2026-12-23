. ./takes.sh >/dev/null
w j_dd Node "$N" "let e = loan_exclusive_read(d) { |z| if (t == u8(0)) { destroy(p, z) } else { destroy(p, z) } };$END"
w j_ddo Node "$N" "let e = if (t == u8(0)) { loan_exclusive_read(d) { |z| destroy(p, z) } } else { loan_exclusive_read(d) { |z| destroy(p, z) } };$END"
w j_tt Node "$N" "let e = loan_exclusive_read(d) { |z| if (t == u8(0)) { let (old, empty) = take(p, z); empty } else { let (old, empty) = take(p, z); empty } };$END"
w j_tto Node "$N" "let e = if (t == u8(0)) { loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty } } else { loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty } };$END"
w j_full Node "$N" "if (t == u8(0)) { let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; $END } else { let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; $END };"
w j_fulld Node "$N" "if (t == u8(0)) { let e = loan_exclusive_read(d) { |z| let (old, empty) = take(p, z); empty }; $END } else { let e = loan_exclusive_read(d) { |z| destroy(p, z) }; $END };"
w j_des Node "$N" "let destroy = u8(3); let e = loan_exclusive_read(d) { |z| destroy(p, z) };$END"
