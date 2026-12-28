fn word_end(text: span<read,u8>, start: usize) -> usize {
    if (start >= len(text)) { return start; } else { };
    if (is_space(read(element(text, start)))) { start } else { word_end(text, start + usize(1)) }
}
fn longest_word(text: span<read,u8>) -> Longest {
    let n = len(text);
    loop (i = usize(0), run = usize(0), start = usize(0), size = usize(0), words = usize(0)) {
        let inside = if (i < n) { !is_space(read(element(text, i))) } else { false };
        if (inside) {
            assert(run <= i);
            continue(i + usize(1), run + usize(1), start, size, words);
        } else { };
        assert(run <= i && words <= i);
        let more = if (run > usize(0)) { words + usize(1) } else { words };
        let better = run > size;
        let new_start = if (better) { i - run } else { start };
        let new_size = if (better) { run } else { size };
        if (i >= n) { break Longest { start: new_start, size: new_size, words: more }; } else { };
        continue(i + usize(1), usize(0), new_start, new_size, more);
    }
}
