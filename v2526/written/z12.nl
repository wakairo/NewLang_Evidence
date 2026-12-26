fn emit(pre: span<read,u8>, v: u32, post: span<read,u8>) -> unit { unit }
fn write_table(table: span<read,u32>) -> unit {
    let k = len(table);
    let a0 = Array<u8,4>{u8(32), u8(32), u8(32), u8(32)}; let a1 = Array<u8,2>{u8(44), u8(10)}; let a2 = Array<u8,2>{u8(44), u8(32)};
    loan_read(a0) { |ind| loan_read(a1) { |nl| loan_read(a2) { |sp|
        loop (n = usize(0)) {
            if (n < k) {
                let q = n % usize(5);
                let pn = if (n == usize(0) || q != usize(0)) { usize(0) } else { usize(4) };
                let i = array_span(ind);
                let v = read(element(table, n));
                let left = k - n;
                if (left == usize(1)) { emit(subspan(i, usize(0), pn), v, subspan(i, usize(0), usize(0))) } else {
                    if (q == usize(4)) { emit(subspan(i, usize(0), pn), v, array_span(nl)) } else { emit(subspan(i, usize(0), pn), v, array_span(sp)) } };
                continue(n + usize(1));
            } else { break unit; }
        }
    } } }
}
fn main() -> unit { let t = Array<u32,7>{u32(0), u32(1), u32(2), u32(3), u32(4), u32(5), u32(6)}; loan_read(t) { |x| write_table(array_span(x)) }; unit }
