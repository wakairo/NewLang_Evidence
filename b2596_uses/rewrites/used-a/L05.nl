fn write_line(bank: ref<write,Bank>, line: Line) -> bool {
    let at = read(bank@line_count);
    if (at >= len(array_span(bank@lines))) { return false; } else { };
    store(bank@line_count, at + usize(1));
    let lines = array_span(bank@lines);
    if (at < len(lines)) { store(element(lines, at), line) } else { };
    true
}
