// Counts rows, and the fields of the widest row. Quotes hide commas and line ends.
struct Shape { rows: usize, widest: usize }
fn shape(s: span<read,u8>) -> Shape {
    if (len(s) > usize(9223372036854775807)) { return Shape { rows: usize(0), widest: usize(0) }; } else { unit };
    loop (i = usize(0), quoted = false, rows = usize(0), fields = usize(1), widest = usize(0)) {
        if (i >= len(s)) { break Shape { rows: rows, widest: widest }; } else { unit };
        let c = read(element(s, i));
        if (c == u8(34)) { continue(i + usize(1), !quoted, rows, fields, widest); } else { unit };
        if (!quoted && c == u8(44)) { continue(i + usize(1), quoted, rows, fields + usize(1), widest); } else { unit };
        if (!quoted && c == u8(10)) {
            continue(i + usize(1), quoted, rows + usize(1), usize(1), if (fields > widest) { fields } else { widest });
        } else { unit };
        continue(i + usize(1), quoted, rows, fields, widest);
    }
}
export(c) fn csv_shape(nonnull s: span<read,u8>, nonnull rows: ref<write,usize>) -> usize {
    let r = shape(s);
    store(rows, r@rows);
    r@widest
}
fn main() -> unit { unit }
