// c = a * b for n by n matrices of m32.
export(c) fn matmul(nonnull a: span<read,u32>, nonnull b: span<read,u32>, nonnull c: span<write,u32>, n: usize) -> bool {
    if (n > usize(1000)) { return false; } else { unit };
    if (len(a) != n * n || len(b) != n * n || len(c) != n * n) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i == n) { break unit; } else { unit };
        loop (j = usize(0)) {
            if (j == n) { break unit; } else { unit };
            let sum = loop (k = usize(0), s = m32(0)) {
                if (k == n) { break s; } else { unit };
                let x = m32(usize(read(element(a, i * n + k))));
                let y = m32(usize(read(element(b, k * n + j))));
                continue(k + usize(1), s + x * y);
            };
            store(element(c, i * n + j), u32(sum));
            continue(j + usize(1));
        };
        continue(i + usize(1));
    };
    true
}
fn main() -> unit { unit }
