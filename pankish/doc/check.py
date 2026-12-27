"""check.py NEWLANGC Pankish_Style.md: each example is accepted, and each mistake that the
document speaks of is refused with the diagnostic it names, or accepted if it says so."""
import re, subprocess, sys, tempfile
N, D = sys.argv[1:]
ex = {m[1]: m[2] for m in re.finditer(r'```pank (\w+)\n(.*?)```', open(D).read(), re.S)}
bad = 0
def t(name, s, want='ACCEPTED'):
    global bad
    with tempfile.NamedTemporaryFile('w', suffix='.nl') as f:
        f.write(s + '\nfn main() -> unit { unit }\n'); f.flush(); r = subprocess.run([N, '--check', f.name], capture_output=True, text=True)
    got = 'ACCEPTED' if r.returncode == 0 else re.search(r'\[([\w-]+)\]', r.stderr)[1]
    bad += got != want; print('as said' if got == want else f'NOT AS SAID, {got}', '|', name, '|', want)
def sub(k, *ab):
    s = ex[k]
    for a, b in ab: assert s.count(a) >= 1, (k, a); s = s.replace(a, b, 1)
    return s
for k, s in ex.items(): t(k, s)
note = ('{ Size, Data, End }', '{ Size, Note, Data, End }')
t('1a, a new state, nothing else changed', sub('1a', note), 'P6-EXHAUSTIVENESS')
new_state = ('return State::Data; } else { unit };\n    assert(n == u8(2))', 'return State::Note; } else { unit };\n    if (n == u8(2)) { return State::Data; } else { unit };\n    assert(n == u8(3))')
t('1a, state and step changed, in_data and the numbers forgotten', sub('1a', note, new_state, ('        End => { unit },', '        Note => { unit }, End => { unit },')))
fix = {'number': ('Size => { u8(0) },', 'Size => { u8(0) }, Note => { u8(1) },'), 'in_data': ('Size => { false },', 'Size => { false }, Note => { false },'), 'step': ('        End => { unit },', '        Note => { unit }, End => { unit },')}
for left in fix: t(f'1b, only {left} forgotten', sub('1b', note, new_state, *[v for k, v in fix.items() if k != left]), 'P6-EXHAUSTIVENESS')
t('1b, all changed', sub('1b', note, new_state, *fix.values()))
t('1b, state forgotten', sub('1b', note, *fix.values()))
t('2a, no branch', sub('2a', ('if (end > len(b)) { return end; } else { unit };', '')), 'SPAN-ELEMENT-BOUNDS')
t('2b, no test', sub('2b', ('if (n == usize(0)) { return n; } else { unit };', '')), 'USIZE-SUBTRACTION-PRECISION')
t('3b, no test before the cut', sub('3b', ('if (n >= len(s)) { return Option<u8>::None; } else { unit };', '')), 'INTEGER-ARITHMETIC-PRECISION')
t('3b, span as a result', ex['3b'] + 'fn z(s: span<read,u8>) -> span<read,u8> { s }', 'SPAN-TYPE-POSITION')
t('3c, Old for Patch', ex['3c'] + 'fn z(o: ref<write,Old>) -> Option<u8> { next(o) }', 'P3-TYPE-MISMATCH')
t('3c, used after close', ex['3c'] + 'fn z(p: Patch) -> Option<u8> { close(p); loan_write(p) { |w| next(w) } }', 'P3-USE-AFTER-CONSUME')
t('3c, never closed', ex['3c'] + 'fn z(p: Patch) -> Option<u8> { loan_write(p) { |w| next(w) } }', 'P5-SCOPE-OBLIGATION')
t('3c, used and closed', ex['3c'] + 'fn z(p: Patch) -> Option<u8> { let r = loan_write(p) { |w| next(w) }; close(p); r }')
t('3c, no test in next', sub('3c', ('if (at >= len(s)) { return Option<u8>::None; } else { unit };\n    store(patch@at, at + usize(1));', '')), 'SPAN-ELEMENT-BOUNDS')
t('3c, the place written from outside', ex['3c'] + 'fn z(p: ref<write,Patch>) -> unit { store(p@at, usize(999)) }')
t('4, no test', sub('4', ('if (i >= len(out)) { return false; } else { unit };', '')), 'SPAN-ELEMENT-BOUNDS')
t('4, from C', ex['4'] + 'export(c) fn z(nonnull out: span<write,Header>) -> unit { unit }', 'EXPORT-PARAMETER')
t('4, by a function of C, no test', ex['4'] + 'extern(c, struct out) type Out;\nunchecked extern(c) fn put_header(out: ref<write,Out>, i: usize, at: usize, size: usize) -> unit;\nfn z(out: ref<write,Out>, i: usize, h: Header) -> unit { put_header(out, i, h@at, h@size) }')
t('5, no test', sub('5', ('if (size == usize(0)) { return usize(0); } else { unit };', '')), 'USIZE-DIVISION-NONZERO')
t('5, read again', sub('5', ('n / size', 'n / read(p@size)')), 'USIZE-DIVISION-NONZERO')
t('5, read again, nothing written', sub('5', ('n / size', 'n / read(p@size)'), ('store(p@used, n);', '')), 'USIZE-DIVISION-NONZERO')
sys.exit(bool(bad))
