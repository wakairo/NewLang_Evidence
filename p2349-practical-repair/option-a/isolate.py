from pathlib import Path

root = Path(__file__).resolve().parent
for name, narrow, wide in (
    ('option', 'Array<Option<u8>,2>', 'Array<Option<u8>,4>'),
    ('result', 'Array<Result<u8,u8>,2>', 'Array<Result<u8,u8>,4>'),
    ('nominal', 'Array<Mark,2>', 'Array<Mark,4>'),
):
    for shape in ('fixed-direct', 'guarded-bound', 'guarded-direct-sum-through-loan'):
        actual = '' if shape.endswith('through-loan') else '-actual'
        code = (root / f'{name}-{shape}{actual}.nl').read_text().replace(narrow, wide)
        line = next(line for line in code.splitlines() if '    let table = ' in line)
        filler = {
            'option': 'Option<u8>::None',
            'result': 'Result<u8,u8>::Err(u8(79))',
            'nominal': 'Mark::Missing',
        }[name]
        code = code.replace(line, line.replace(' };', f', {filler}, {filler} }};'))
        code = code.replace('inspect(table, usize(2))', 'inspect(table, usize(4))')
        (root / f'isolate-extent4-{name}-{shape}.nl').write_text(code)

(root / 'isolate-loop-read-option4.nl').write_text("""fn inspect(table: Array<Option<u8>,4>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        let scanned = loop (cursor = offset) {
            if (cursor < len(window)) {
                let chosen = match read(element(window, cursor)) {
                    Some(value) => { value },
                    None => { u8(79) },
                };
                if (chosen == u8(0)) {
                    continue(cursor + usize(1));
                } else {
                    break chosen;
                }
            } else {
                break u8(11);
            }
        };
        scanned
    };
    let report = if (token == u8(11)) { Option<u8>::None } else { Option<u8>::Some(token) };
    match report { Some(value) => { value }, None => { u8(79) } }
}

fn main() -> unit {
    let table = Array<Option<u8>,4>{ Option<u8>::Some(u8(0)), Option<u8>::Some(u8(47)),
                                   Option<u8>::None, Option<u8>::None };
    assert(inspect(table, usize(0)) == u8(47));
    assert(inspect(table, usize(2)) == u8(79));
    assert(inspect(table, usize(4)) == u8(79));
    unit
}
""")
scope = (root / 'isolate-loop-read-option4.nl').read_text()
extracted = scope.replace('let chosen = match read(element(window, cursor)) {\n                    Some(value) => { value },\n                    None => { u8(79) },\n                };', 'let chosen = observe(read(element(window, cursor)));')
extracted = """fn observe(input: Option<u8>) -> u8 {
    match input { Some(value) => { value }, None => { u8(79) } }
}

""" + extracted
(root / 'isolate-loop-read-option4-extracted.nl').write_text(extracted)
loopless = (root / 'isolate-extent4-option-guarded-bound.nl').read_text()
with_prematch = loopless.replace('        if (offset < len(window)) {', """        let start = loop (cursor = offset) {
            if (cursor < len(window)) {
                let seen = observe(read(element(window, cursor)));
                if (seen == u8(0)) { continue(cursor + usize(1)); }
                else { break cursor; }
            } else { break cursor; }
        };
        if (start < len(window)) {""").replace('read(element(window, offset))', 'read(element(window, start))')
with_prematch = """fn observe(input: Option<u8>) -> u8 {
    match input { Some(value) => { value }, None => { u8(79) } }
}

""" + with_prematch
(root / 'isolate-after-loop-read-option4.nl').write_text(with_prematch)

for name in ('yes', 'no'):
    borrowed = """        let window = array_span(root);
        let packet = classify(read(element(window, usize(1))));
        match packet { Some(value) => { value }, None => { u8(79) } }"""
    payload = """fn classify(input: u8) -> Option<u8> {
    if (input == u8(0)) { Option<u8>::None } else { Option<u8>::Some(input) }
}
"""
    source = payload + """fn inspect(table: Array<u8,2>) -> u8 {
    let token = loan_read(table) { |root|
""" + borrowed + """
    };
    let report = Option<u8>::Some(token);
    match report { Some(value) => { value }, None => { u8(79) } }
}
fn main() -> unit {
    let table = Array<u8,2>{ u8(2), u8(47) };
    assert(inspect(table) == u8(47));
    unit
}
"""
    if name == 'no':
        source = source.replace(borrowed, """        let window = array_span(root);
        read(element(window, usize(1)))""")
    (root / f'isolate-u8-helper-{name}.nl').write_text(source)
