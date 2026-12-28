struct Stats { words: usize, lines: usize, longest: usize }

fn is_space(c: u8) -> bool {
    c == u8(32) || c == u8(10) || c == u8(9)
}

fn larger(a: usize, b: usize) -> usize {
    if (a < b) { b } else { a }
}

fn measure(text: span<read,u8>) -> Stats {
    let n = len(text);
    loop (i = usize(0), words = usize(0), lines = usize(0), run = usize(0), longest = usize(0)) {
        if (i < n) {
            let c = read(element(text, i));
            assert(words <= i && lines <= i && run <= i);
            let next_lines = if (c == u8(10)) { lines + usize(1) } else { lines };
            if (is_space(c)) {
                continue(i + usize(1), words, next_lines, usize(0), larger(longest, run));
            } else {
                let next_words = if (run == usize(0)) { words + usize(1) } else { words };
                continue(i + usize(1), next_words, next_lines, run + usize(1), longest);
            }
        } else {
            break Stats { words: words, lines: lines, longest: larger(longest, run) };
        }
    }
}

fn main() -> unit {
    let text = @"the quick brown fox\njumps  over\tthe lazy dog\n";
    let stats = loan_read(text) { |r| measure(array_span(r)) };
    assert(stats@words == usize(9));
    assert(stats@lines == usize(2));
    assert(stats@longest == usize(5));
    let blank = Array<u8,0>{};
    let none = loan_read(blank) { |r| measure(array_span(r)) };
    assert(none@words == usize(0) && none@lines == usize(0) && none@longest == usize(0));
    let one = @"wonderful";
    let single = loan_read(one) { |r| measure(array_span(r)) };
    assert(single@words == usize(1) && single@longest == usize(9));
}
