from pathlib import Path

root = Path(__file__).resolve().parent
specs = {
    'option': ('', 'Option<u8>', 'Option<u8>::None', 'Option<u8>::Some(u8(47))', 'Some(value) => { value }, None => { u8(79) }', 'Option<u8>::Some(value)'),
    'result': ('', 'Result<u8,u8>', 'Result<u8,u8>::Err(u8(79))', 'Result<u8,u8>::Ok(u8(47))', 'Ok(value) => { value }, Err(fallback) => { fallback }', 'Result<u8,u8>::Ok(value)'),
    'nominal': ('sum Mark { Present(u8), Missing }\n', 'Mark', 'Mark::Missing', 'Mark::Present(u8(47))', 'Present(value) => { value }, Missing => { u8(79) }', 'Mark::Present(value)'),
}
oracles = []
for family, (declaration, item_type, missing, present, arms, construct) in specs.items():
    for index_mode in ('fixed', 'guarded'):
        index = 'usize(1)' if index_mode == 'fixed' else 'offset'
        index_formal = '' if index_mode == 'fixed' else ', offset: usize'
        begins = '' if index_mode == 'fixed' else 'if (offset < len(window)) {\n'
        ends = '' if index_mode == 'fixed' else '} else { u8(11) }\n'
        for scrutinee in ('direct', 'bound', 'helper'):
            read = f'read(element(window, {index}))'
            if scrutinee == 'direct':
                introduction = ''
                scrutinee_expression = read
            elif scrutinee == 'bound':
                introduction = f'            let packet = {read};\n'
                scrutinee_expression = 'packet'
            else:
                introduction = f'            let packet = relay({read});\n'
                scrutinee_expression = 'packet'
            relay = f'fn relay(packet: {item_type}) -> {item_type} {{ packet }}\n' if scrutinee == 'helper' else ''
            for actual in (False, True):
                stem = f'{family}-{index_mode}-{scrutinee}-{"actual" if actual else "definition"}'
                code = f"""{declaration}{relay}
fn inspect(table: Array<{item_type},2>{index_formal}) -> u8 {{
    let token = loan_read(table) {{ |root|
        let window = array_span(root);
        {begins}{introduction}            match {scrutinee_expression} {{ {arms} }}
        {ends}    }};
    let report = if (token == u8(11)) {{ {missing} }} else {{ {construct.replace('(value)', '(token)')} }};
    match report {{ {arms} }}
}}

fn main() -> unit {{
"""
                if actual:
                    code += f"    let table = Array<{item_type},2>{{ {missing}, {present} }};\n"
                    for offset, expected in [(1, 47)] if index_mode == 'fixed' else [(1, 47), (0, 79), (2, 79)]:
                        suffix = '' if index_mode == 'fixed' else f', usize({offset})'
                        code += f"    assert(inspect(table{suffix}) == u8({expected}));\n"
                    oracles.append(f'{stem}: every native assertion verifies runtime payload / absent / bounded fallback of 47/79')
                code += '    unit\n}\n'
                (root / (stem + '.nl')).write_text(code.lstrip())
    stem = f'{family}-guarded-direct-sum-through-loan'
    code = f"""{declaration}
fn inspect(table: Array<{item_type},2>, offset: usize) -> u8 {{
    let report = loan_read(table) {{ |root|
        let window = array_span(root);
        if (offset < len(window)) {{
            let packet = read(element(window, offset));
            match packet {{
                {arms.replace('{ value }', '{ ' + construct + ' }').replace('{ u8(79) }', '{ ' + missing + ' }').replace('{ fallback }', '{ Result<u8,u8>::Err(fallback) }')}
            }}
        }} else {{ {missing} }}
    }};
    match report {{ {arms} }}
}}

fn main() -> unit {{
    let table = Array<{item_type},2>{{ {missing}, {present} }};
    assert(inspect(table, usize(1)) == u8(47));
    assert(inspect(table, usize(0)) == u8(79));
    assert(inspect(table, usize(2)) == u8(79));
    unit
}}
"""
    (root / (stem + '.nl')).write_text(code.lstrip())
    oracles.append(f'{stem}: runtime positive 47 and two fallback 79 assertions')
(root / 'oracle.txt').write_text('\n'.join(oracles) + '\n')
