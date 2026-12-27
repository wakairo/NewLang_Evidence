"""check.py NEWLANGC Pankish_Style.md: each example is accepted, and each mistake that the
document speaks of is refused with the diagnostic it names, or accepted if it says so."""
import re, subprocess, sys, tempfile
N, D = sys.argv[1:]
ex = {m[1]: m[2] for m in re.finditer(r'```pank (\w+)\n(.*?)```', open(D).read(), re.S)}
ex['1c'] = ex['1b'] + ex['1c']; ex['2c'] = ex['2b'] + ex['2c']   # these two use the example before them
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
t('1b, state forgotten, the table', sub('1c', note, *fix.values()))
t('2c, no assert', sub('2c', ('assert(n <= size);', '')), 'USIZE-ADDITION-PRECISION')
t('2c, no test before the cut', sub('2c', ('if (start > end || end > len(b)) { return Option<usize>::None; } else { unit };', '')), 'USIZE-SUBTRACTION-PRECISION')
t('2a, the branch as an assert', sub('2a', ('if (end > len(b)) { return end; } else { unit };', 'let n = len(b); assert(end <= n);')))
t('2a, no branch', sub('2a', ('if (end > len(b)) { return end; } else { unit };', '')), 'SPAN-ELEMENT-BOUNDS')
t('2b, no test', sub('2b', ('if (n == usize(0)) { return n; } else { unit };', '')), 'USIZE-SUBTRACTION-PRECISION')
t('3a, a released input is read', ex['3a'] + 'fn z(h: HeapArray<u8>) -> Option<u8> { release_heap(h); loan_read(h) { |r| at_place(array_span(r), usize(0)) } }', 'P3-USE-AFTER-CONSUME')
t('3a, released while its range is in use', ex['3a'] + 'fn z(h: HeapArray<u8>) -> Option<u8> { loan_read(h) { |r| let s = array_span(r); release_heap(h); at_place(s, usize(0)) } }', 'P3-REF-CONFLICT')
t('3a, the place that is left, in the next input', ex['3a'] + 'fn z(one: HeapArray<u8>, two: HeapArray<u8>) -> Option<u8> { let at = loan_read(one) { |r| len(array_span(r)) }; release_heap(one); let x = loan_read(two) { |r| at_place(array_span(r), at) }; release_heap(two); x }')
t('3b, no test before the cut', sub('3b', ('if (n >= len(s)) { return Option<u8>::None; } else { unit };', '')), 'INTEGER-ARITHMETIC-PRECISION')
t('3b, span as a result', ex['3b'] + 'fn z(s: span<read,u8>) -> span<read,u8> { s }', 'SPAN-TYPE-POSITION')
t('3c, Old for Patch', ex['3c'] + 'fn z(o: ref<write,Old>) -> Option<u8> { next(o) }', 'P3-TYPE-MISMATCH')
t('3c, used after close', ex['3c'] + 'fn z(p: Patch) -> Option<u8> { close(p); loan_write(p) { |w| next(w) } }', 'P3-USE-AFTER-CONSUME')
t('3c, never closed', ex['3c'] + 'fn z(p: Patch) -> Option<u8> { loan_write(p) { |w| next(w) } }', 'P5-SCOPE-OBLIGATION')
t('3c, used and closed', ex['3c'] + 'fn z(p: Patch) -> Option<u8> { let r = loan_write(p) { |w| next(w) }; close(p); r }')
t('3c, no test in next', sub('3c', ('if (at >= len(s)) { return Option<u8>::None; } else { unit };\n    store(patch@at, at + usize(1));', '')), 'SPAN-ELEMENT-BOUNDS')
t('3c, the place written from outside', ex['3c'] + 'fn z(p: ref<write,Patch>) -> unit { store(p@at, usize(999)) }')
t('3c, two of the same type, the wrong one', ex['3c'] + 'fn z(p: Patch, q: Patch) -> Option<u8> { let x = loan_write(p) { |w| next(w) }; let r = loan_write(p) { |w| next(w) }; close(p); close(q); r }')
t('4b, no test for a negative number', sub('4b', ('if (r < i32(0)) { return Option<usize>::None; } else { unit };', '')), 'NUMERIC-CONVERSION-PRECISION')
t('4b, no test of the count', sub('4b', ('if (n > len(out)) { return Option<usize>::None; } else { unit };', '')))
t('4, no test', sub('4', ('if (i >= len(out)) { return false; } else { unit };', '')), 'SPAN-ELEMENT-BOUNDS')
t('4, from C', ex['4'] + 'export(c) fn z(nonnull out: span<write,Header>) -> unit { unit }', 'EXPORT-PARAMETER')
t('4, by a function of C, no test', ex['4'] + 'extern(c, struct out) type Out;\nunchecked extern(c) fn put_header(out: ref<write,Out>, i: usize, at: usize, size: usize) -> unit;\nfn z(out: ref<write,Out>, i: usize, h: Header) -> unit { put_header(out, i, h@at, h@size) }')
T5 = ('if (size == usize(0)) { return usize(0); } else { unit };', ''); T5b = ('if (read(p@size) == usize(0)) { return usize(0); } else { unit };', '')
w, W = 'store(p@used, n);', 'store(p@used, n); store(p@size, n);'
t('5a, no test', sub('5a', T5), 'USIZE-DIVISION-NONZERO')
t('5b, no test', sub('5b', T5b), 'USIZE-DIVISION-NONZERO')
t('5a, the field is written between', sub('5a', (w, W)))
t('5b, the field is written between', sub('5b', (w, W)), 'USIZE-DIVISION-NONZERO')
t('5b, a function that is called writes the field', sub('5b', (w, 'put(p, n);')) + 'fn put(p: ref<write,Page>, n: usize) -> unit { store(p@size, n) }', 'USIZE-DIVISION-NONZERO')
two = 'struct Page { size: usize, used: usize }\nfn f(p: ref<write,Page>, q: ref<write,Page>, n: usize) -> usize { if (read(p@size) == usize(0)) { return usize(0); } else { unit }; store(q@size, n); n / read(p@size) }\n'
t('5, two refs, not called', two)
t('5, two refs, one object', two + 'fn z(w: ref<write,Page>, n: usize) -> usize { f(w, w, n) }', 'USIZE-DIVISION-NONZERO')
t('5, two refs, one object, a number that is not zero', two + 'fn z(w: ref<write,Page>) -> usize { f(w, w, usize(5)) }')
sys.exit(bool(bad))
