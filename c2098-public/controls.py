from pathlib import Path
import subprocess
import sys

compiler = Path(sys.argv[1]).resolve()
original = Path('source/tests/p2095/decoder.nl').read_text().replace('usize(203)', 'usize(205)')
dest = '    let destination = DecodeDestination{mode: u8(62), marker: u8(211)};\n'
cond = '    let displaced = if (decision) {'
replace = 'replace(slot, u8(173))'
loan = 'loan_write(destination@mode) { |slot| ' + replace + ' }'
call = 'too_short(remaining, width)'
named = '    let short = ' + call + ';\n    let decision = short;\n'
width = '    let width = usize(54);\n'
helper = '    remaining < requested'
tests = {
    'fixture': original,
    'root-copy-chain': original.replace(width, width + '    let w1 = width;\n    let w2 = w1;\n    let r1 = remaining;\n    let r2 = r1;\n').replace(call, 'too_short(r2, w2)').replace(cond, '    let d2 = decision;\n    let d3 = d2;\n    let displaced = if (d3) {'),
    'decl-caller-before-aggregate': original.replace(dest, '').replace(cond, dest + cond),
    'decl-scalar-order': original.replace(width, '').replace(dest, width + dest),
    'forward-use': original.replace(width, '').replace(cond, width + cond),
    'lexical-nested-if': original.replace(cond, '    let displaced = { if (decision) {').replace('    };\n    let current', '    } };\n    let current'),
    'lexical-sibling-shadow': original.replace(cond, '    { let decision = u8(0); decision; unit };\n' + cond),
    'lexical-inner-bool-alias': original.replace(cond, '    let displaced = { let alias = decision; if (alias) {').replace('    };\n    let current', '    } };\n    let current'),
    'wrapped-width-alias': original.replace(width, width + '    let w = { width };\n').replace(call, 'too_short(remaining, w)'),
    'wrapped-bool-alias': original.replace('let decision = short;', 'let decision = { short };'),
    'wrapped-actual': original.replace(call, 'too_short({ remaining }, width)'),
    'inline-width-actual': original.replace(call, 'too_short(remaining, usize(54))'),
    'inline-subtraction-actual': original.replace(call, 'too_short(extent - cursor, width)'),
    'field-carrier-block': original.replace('DecodeDestination{mode: u8(62), marker: u8(211)};', '{ DecodeDestination{mode: u8(62), marker: u8(211)} };'),
    'field-carrier-alias': original.replace(dest, dest + '    let other = destination;\n').replace('destination@', 'other@'),
    'incoming-root-copy': original.replace(cond, '    let next = u8(173);\n    let alias = next;\n' + cond).replace(replace, 'replace(slot, alias)'),
    'incoming-arm-copy': original.replace(loan, 'let next = u8(173); let alias = next; ' + loan.replace(replace, 'replace(slot, alias)')),
    'incoming-loan-copy': original.replace(replace, 'let next = u8(173); let alias = next; replace(slot, alias)'),
    'incoming-loan-shadow': original.replace(cond, '    let next = u8(77);\n' + cond).replace(replace, 'let next = u8(173); replace(slot, next)'),
    'named-displaced-in-loan': original.replace(replace, 'let old = ' + replace + '; old'),
    'named-displaced-in-arm': original.replace(loan, 'let old = ' + loan + '; old'),
    'two-helper-bool-decls': original.replace(helper, '    let comparison = remaining < requested;\n    let copy = comparison;\n    copy'),
    'helper-formal-alias': original.replace(helper, '    let left = remaining;\n    left < requested'),
    'helper-one-bool-return': original.replace(helper, '    let comparison = remaining < requested;\n    return comparison;'),
    'no-field-readbacks': original.replace('    let current = destination@mode;\n    let sibling = destination@marker;\n', '').replace('    current;\n    sibling;\n', ''),
    'no-call-inline-comparison': original.replace(named + cond, '    let displaced = if (remaining < width) {'),
    'no-call-named-compare-then-loan-copy': original.replace(named + cond, '    let displaced = if (remaining < width) {').replace(replace, 'let old = ' + replace + '; old'),
    'terminal-prep': original.replace('return unit;', 'let label = u8(7); label; return unit;'),
    'terminal-statement-block': original.replace('return unit;', '{ return unit; };'),
    'terminal-unit-operand-block': original.replace('return unit;', 'return { unit };'),
    'arm-takes-other-u8': original.replace(loan, loan + '; u8(39)'),
    'arm-statement-block': original.replace(loan, '{ u8(47); unit }; ' + loan),
    'arm-sibling-read': original.replace(loan, 'let other = destination@marker; other; ' + loan),
    'pre-if-field-read': original.replace(cond, '    let other = destination@marker; other;\n' + cond),
    'normal-source-literal-width-block': original.replace(width, '    let width = { usize(54) };\n'),
    'both-literal-actuals': original.replace('extent - cursor', 'usize(55)'),
    'second-actual-subtraction': original.replace(width, '    let n = usize(1);\n    let width = remaining - n;\n'),
    'normal-arm-first': original.replace('return unit;\n    } else {\n        ' + loan, loan + '\n    } else {\n        return unit;'),
    'decl-caller-before-aggregate-reversed': original.replace(dest, '').replace(cond, dest + cond).replace(call, 'too_short(width, remaining)'),
}
for name in ('terminal-prep', 'terminal-statement-block', 'terminal-unit-operand-block', 'arm-takes-other-u8', 'arm-statement-block', 'arm-sibling-read', 'normal-arm-first'):
    tests['inline-' + name] = tests[name].replace(named + cond, '    let displaced = if (remaining < width) {')
folder = Path('controls')
folder.mkdir(exist_ok=True)
for name, text in tests.items():
    src = folder / f'{name}.nl'
    src.write_text(text)
    check = subprocess.run([compiler, '--check', src], capture_output=True)
    emitted = subprocess.run([compiler, src], capture_output=True)
    cc_status = '-'
    if not emitted.returncode:
        target = src.with_suffix('.c')
        target.write_bytes(emitted.stdout)
        exe = src.with_suffix('.out')
        cc = subprocess.run(['gcc','-std=c17','-Wall','-Wextra','-Wpedantic','-Werror','-O2',target,'-o',exe],capture_output=True)
        ran = subprocess.run([exe.resolve()], capture_output=True) if not cc.returncode else None
        cc_status = f'{cc.returncode}/{ran.returncode if ran else "-"}'
    print(f'{name} {check.returncode}/{emitted.returncode}/{cc_status}', (check.stderr or emitted.stderr).splitlines()[:1])
