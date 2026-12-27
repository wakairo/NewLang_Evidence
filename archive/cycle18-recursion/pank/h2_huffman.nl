// Makes a Huffman code for the bytes of a text and writes the text with it, as 0 and 1.
// The nodes 0 to 255 are the bytes. In them left and right are 0.
struct Node { weight: u64, left: usize, right: usize, used: bool }
struct Code { bits: u64, length: usize }

fn assign(nodes: span<read,Node>, at: usize, bits: u64, length: usize, codes: span<write,Code>) -> bool {
    if (at < usize(256)) {
        if (at >= len(codes)) { return false; } else { unit };
        // A text of one letter needs a bit too.
        store(element(codes, at), Code { bits: bits, length: if (length == usize(0)) { usize(1) } else { length } });
        return true;
    } else { unit };
    if (at >= len(nodes) || bits > u64(4611686018427387903) || length >= usize(62)) { return false; } else { unit };
    let node = read(element(nodes, at));
    let next = bits * u64(2);
    if (assign(nodes, node@left, next, length + usize(1), codes)) { unit } else { return false; };
    assign(nodes, node@right, next + u64(1), length + usize(1), codes)
}

// The free node with the smallest weight, or len(nodes) if there is none.
fn lightest(nodes: span<read,Node>, count: usize) -> usize {
    loop (i = usize(0), best = len(nodes), weight = u64(0)) {
        if (i >= count || i >= len(nodes)) { return best; } else { unit };
        let n = read(element(nodes, i));
        if (n@used || n@weight == u64(0)) { continue(i + usize(1), best, weight); } else { unit };
        if (best == len(nodes) || n@weight < weight) { continue(i + usize(1), i, n@weight); } else { continue(i + usize(1), best, weight); }
    }
}
fn count_bytes(text: span<read,u8>, nodes: span<write,Node>) -> unit {
    loop (i = usize(0)) {
        if (i >= len(text)) { return unit; } else { unit };
        let c = usize(read(element(text, i)));
        if (c < len(nodes)) {
            let node = element(nodes, c);
            let w = read(node@weight);
            if (w < u64(1000000000000)) { store(node@weight, w + u64(1)); } else { unit };
        } else { unit };
        continue(i + usize(1));
    }
}
// Joins the two lightest nodes until one is left; the result is its place.
fn build(nodes: span<write,Node>) -> usize {
    loop (count = usize(256)) {
        let a = lightest(nodes, count);
        if (a >= len(nodes)) { return a; } else { unit };
        let first = element(nodes, a);
        store(first@used, true);
        let b = lightest(nodes, count);
        if (b >= len(nodes) || count >= len(nodes)) { return a; } else { unit };
        let second = element(nodes, b);
        store(second@used, true);
        let x = read(first@weight);
        let y = read(second@weight);
        if (x > u64(1000000000000000) || y > u64(1000000000000000)) { return len(nodes); } else { unit };
        store(element(nodes, count), Node { weight: x + y, left: a, right: b, used: false });
        continue(count + usize(1));
    }
}
fn write_code(code: Code, to: span<write,u8>, from: usize) -> unit {
    loop (left = code@length, bits = code@bits) {
        if (left == usize(0)) { return unit; } else { unit };
        let k = left - usize(1);
        if (from < len(to)) {
            if (k < { len(to) - from }) { store(element(to, from + k), if ({ bits % u64(2) } == u64(1)) { u8(49) } else { u8(48) }); } else { unit };
        } else { unit };
        continue(k, bits / u64(2));
    }
}
// The number of 0 and 1, or -1 if they do not fit.
fn write_text(text: span<read,u8>, codes: span<read,Code>, to: span<write,u8>) -> i64 {
    loop (i = usize(0), used = usize(0)) {
        if (i >= len(text)) { return if (used <= usize(9223372036854775807)) { i64(used) } else { i64(-1) }; } else { unit };
        let c = usize(read(element(text, i)));
        if (c >= len(codes) || used > len(to)) { return i64(-1); } else { unit };
        let code = read(element(codes, c));
        if (code@length > { len(to) - used }) { return i64(-1); } else { unit };
        write_code(code, to, used);
        continue(i + usize(1), used + code@length);
    }
}
export(c) fn huffman(nonnull text: span<read,u8>, nonnull to: span<write,u8>) -> i64 {
    if (len(text) == usize(0)) { return i64(0); } else { unit };
    match try_heap_array<Node>(usize(511)) {
        None => { i64(-2) },
        Some(nodes) => {
            match try_heap_array<Code>(usize(256)) {
                None => { release_heap(nodes); i64(-2) },
                Some(codes) => {
                    let size = loan_write(nodes) { |n|
                        loan_write(codes) { |c|
                            let tree = array_span(n);
                            let table = array_span(c);
                            count_bytes(text, tree);
                            let top = build(tree);
                            if (assign(tree, top, u64(0), usize(0), table)) { write_text(text, table, to) } else { i64(-1) }
                        }
                    };
                    release_heap(codes);
                    release_heap(nodes);
                    size
                },
            }
        },
    }
}
