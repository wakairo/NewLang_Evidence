from pathlib import Path

output = Path(__file__).resolve().parent / 'first-inputs'
start = '''fn scan(data: Array<Option<u8>,3>, start: usize) -> Option<u8> {
    let answer = loan_read(data) { |original|
        let window = array_span(original);
        let limit = len(window);
'''
finish = '''    };
    answer
}

fn main() -> unit {
    let input = Array<Option<u8>,3>{Option<u8>::None, Option<u8>::Some(u8(83)), Option<u8>::Some(u8(12))};
    let result = scan(input, usize(1));
    let byte = match result { Some(payload) => { payload }, None => { u8(211) } };
    let edge = scan(input, usize(3));
    let fallback = match edge { Some(payload) => { payload }, None => { u8(211) } };
    assert(byte == u8(83));
    assert(fallback == u8(211));
    unit
}
'''
selected = '''let current = read(element(window, cursor));
let decoded = match current {
    Some(payload) => { payload },
    None => { u8(0) },
};
'''

def indent(source, level):
    return ''.join(' ' * level + line + '\n' for line in source.splitlines())


def wrapped(name, selected_body, outer=False):
    if outer:
        code = ('        let cursor = loop (index = start) { break index; };\n'
                '        let byte = if (cursor < limit) {\n'
                + indent(selected_body + 'decoded\n', 12) + '        } else { u8(0) };\n')
    else:
        code = ('        let byte = loop (cursor = start) {\n'
                '            if (cursor < limit) {\n'
                + indent(selected_body + 'break decoded;\n', 16) +
                '            } else { break u8(0); }\n        };\n')
    output.joinpath(name + '.nl').write_text(start + code +
        '        if (byte == u8(0)) { Option<u8>::None } else { Option<u8>::Some(byte) }\n' + finish)


wrapped('copy-match-after-loop', selected, outer=True)
wrapped('copy-match-in-loop', selected)
wrapped('literal-match-in-loop', selected.replace('read(element(window, cursor))', 'Option<u8>::Some(u8(83))'))
terminal_base = output.joinpath('copy-match-in-loop.nl').read_text()
output.joinpath('copy-match-loop-reached-next-iteration.nl').write_text(
    terminal_base.replace('break decoded;', 'if (decoded == u8(0)) { continue(cursor + usize(1)); } else { break decoded; }').replace('scan(input, usize(1))', 'scan(input, usize(0))'))
output.joinpath('copy-match-direct-in-loop.nl').write_text(
    terminal_base.replace('let current = read(element(window, cursor));\n                let decoded = match current', 'let decoded = match read(element(window, cursor))'))
output.joinpath('noloop-read-copy-match.nl').write_text(
    output.joinpath('copy-match-after-loop.nl').read_text().replace('loop (index = start) { break index; }', 'start'))
