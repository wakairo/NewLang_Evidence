// The most frequent byte, and how many times it is there.
export(c) fn mode(nonnull s: span<read,u8>, times: ref<write,u32>) -> u8 {
    let table = Array<u32,256>::fill(u32(0));
    loan_write(table) { |w|
        let t = array_span(w);
        loop (i = usize(0)) {
            if (i == len(s)) { break unit; } else { unit };
            let slot = element(t, usize(read(element(s, i))));
            let n = read(slot);
            if (n < u32(4294967295)) { store(slot, n + u32(1)); } else { unit };
            continue(i + usize(1));
        };
        loop (c = usize(1), best = usize(0)) {
            if (c == len(t)) { store(times, read(element(t, best))); break u8(best); } else { unit };
            if (read(element(t, c)) > read(element(t, best))) { continue(c + usize(1), c); } else { continue(c + usize(1), best); }
        }
    }
}
fn main() -> unit { unit }
