"""Reconstruct the frozen F controls and prepare the local decision oracle."""
import json
from pathlib import Path

root = Path.cwd().parent
given = root/'public-cases/cycle25'
follow = given/'c-f-local-followup'
hosted = given/'c-f-hosted-controls'
src = root/'ownership/tests/p2557'
records = {}
loop_trace = ["A1:1 A2:1 F2 F1", "N1:1", "A1:1 N2:1 F1"]
hold_trace = ["A1:40 A2:40 F2 F1", "N1:40", "A1:40 N2:40 F1"]
domain_trace = ["A1:1 F1","N1:1"]

def add(group, name, source, good=None, code=None, baseline=None):
    file = Path('inputs')/group/name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(source.read_bytes() if isinstance(source, Path) else source.encode())
    info = {'version': group, 'trace': good, 'diagnostic': code}
    if baseline is not None:
        info['baseline_diagnostic'] = baseline
    records[str(file)] = info

base = (src/'owner-continue/owner-two-root-fields.nl').read_text()
three = base.replace('usize(2)', 'usize(3)').replace(
    'deallocate(left_grant, left_raw);\n                    deallocate(right_grant, right_raw)',
    'deallocate(right_grant, right_raw);\n                    deallocate(left_grant, left_raw)')
assert three != base and three == (follow/'three-iterations.nl').read_text()
add('ownership','loop-three-break.nl',three,loop_trace)
for name, text, code in [
    ('loop-second-oom-leak.nl',three.replace('None => { deallocate(first_grant, first_raw) }','None => { unit }'),'P6-AVAILABILITY-JOIN'),
    ('loop-continue-wrong-backing.nl',
     three.replace('continue(Owners { left: left, left_grant: left_grant, left_life: left_life,\n                                right: right, right_grant: right_grant',
                   'continue(Owners { left: left, left_grant: right_grant, left_life: left_life,\n                                right: right, right_grant: left_grant'),
     'P14-LOOP-CARRY'),
    ('loop-wrong-governing-domain.nl',
     three.replace('let k1 = loan_read(left_life)', 'let k1 = loan_read(right_life)'),'ALLOCATED-DOMAIN-MISMATCH'),
    ('loop-loan-escapes.nl',
     three.replace('let k1 = loan_read(left_life) { |stable| let r = ref_from_ptr(read, left, stable); read(r@key) };',
                   'let dangling = loan_read(left_life) { |stable| ref_from_ptr(read, left, stable) };\n                    let k1 = read(dangling@key);'),
     'P8-EXIT-DEPENDENCY'),
]:
    assert three != text
    add('ownership',name,text,code=code)
start = three.index('                    let final = loop')
body = three.index('                            break Owners',start)
tail = three.index('                    let k1 =',body)
end = three.index('\n                },',tail)
import textwrap
out = [
    three[:start],
    three[start:body].replace('let final = loop','loop'),
    textwrap.indent(textwrap.dedent(three[tail:end]), ' '*28),
    ';\n                            return unit;\n                        }\n                    }',
    three[end:]
]
returned = ''.join(out)
add('ownership','loop-three-return.nl',returned,loop_trace)
add('ownership','loop-return-leak.nl',returned.replace('                            deallocate(right_grant, right_raw);\n',''),code='P5-SCOPE-OBLIGATION')
add('ownership','loop-copy-and-slot.nl',src/'owner-continue/owner-copy-data-and-slot.nl', [""],None)
add('ownership','loop-closed-typed-write.nl',src/'owner-continue/owner-typed-root-write.nl',domain_trace)
for name,size in [('exact-native.nl',40),('letter_case.pank',1),('corresponding.nl',40)]:
    add('ownership',name,src/'holding'/name,[f'A1:{size} A2:{size} F1 F2',f'N1:{size}',f'A1:{size} N2:{size} F1'])
for name in ['holding-reordered','holding-omitted','double-relay','double-relay-omitted']:
    is_negative=name.endswith('omitted')
    pairs=['A1:3x1 F1 A2:3x1 F2','N1:3x1 A2:3x1 F2','A1:3x1 F1 N2:3x1'] if name=='double-relay' else hold_trace
    add('ownership',name+'.nl', hosted/'holding/inputs'/(name+'.nl'),
        None if is_negative else pairs,
        'P5-SCOPE-OBLIGATION' if is_negative else None)

pair_src=(follow/'byte-pair/relay-pair.nl').read_text()
pair_traces=[line.split('\t')[1].strip() for line in (follow/'byte-pair/trace.tsv').read_text().splitlines() if line.strip()]
for filename in ['direct-pair','relay-pair','reuse-moved','omit-release']:
    diag={'reuse-moved':'P3-USE-AFTER-CONSUME','omit-release':'P5-SCOPE-OBLIGATION'}.get(filename)
    add('ownership',filename+'.nl',follow/'byte-pair'/(filename+'.nl'),None if diag else pair_traces,diag)
pair=pair_src.replace(
    'fn observe(d: Delivery, expected_len: usize) -> unit {',
    'fn observe(d: Delivery, expected_len: usize, pattern: u8) -> unit {')
pair=pair.replace('            assert(observed == expected_len);',
    '''            assert(observed == expected_len);
            let marker = loan_read(a) { |r|
                let s = array_span(r);
                if (usize(0) < len(s)) { u8(read(element(s, usize(0)))) } else { u8(0) }
            };
            assert(marker == pattern);''')
pair=pair.replace(
    '                    observe(relay(relay(deliver(right, false))), second_len);',
    '''                    loan_write(left) { |w| store(element(array_span(w), usize(0)), byte(u8(41))); };
                    loan_write(right) { |w|
                        let s = array_span(w);
                        if (usize(0) < len(s)) { store(element(s, usize(0)), byte(u8(67))) } else { unit }
                    };
                    observe(relay(relay(deliver(right, false))), second_len, u8(67));
                    let left_marker = loan_read(left) { |r| u8(read(element(array_span(r), usize(0)))) };
                    assert(left_marker == u8(41));''')
pair=pair.replace('observe(relay(relay(deliver(left, true))), usize(3));',
                  'observe(relay(relay(deliver(left, true))), usize(3), u8(41));')
add('ownership','byte-distinct-markers.nl',pair,pair_traces)

byte='''sum Delivery { Empty, Carry(HeapArray<byte>), }
fn route(old: HeapArray<byte>) -> Delivery {
    match try_heap_array<byte>(usize(1)) {
        None => { release_heap(old); Delivery::Empty },
        Some(fresh) => { release_heap(old); Delivery::Carry(fresh) },
    }
}
fn relay1(a: HeapArray<byte>) -> Delivery { route(a) }
fn relay2(a: HeapArray<byte>) -> Delivery { relay1(a) }
fn main() -> unit {
    match try_heap_array<byte>(usize(5)) {
        None => { unit },
        Some(old) => {
            let previous = loan_read(old) { |r| len(array_span(r)) };
            match relay2(old) {
                Empty => { unit },
                Carry(current) => {
                    let actual = loan_read(current) { |r| len(array_span(r)) };
                    assert(actual == usize(1));
                    let result = loan_read(current) { |r|
                        let s = array_span(r);
                        if (usize(3) < len(s)) { u8(read(element(s, usize(3)))) } else { u8(59) }
                    };
                    assert(result == u8(59));
                    release_heap(current)
                },
            }
        },
    }
}
'''
byte_tr = ['A1:5x1 A2:1x1 F1 F2','N1:5x1','A1:5x1 N2:1x1 F1']
add('ownership','byte-current-bound.nl',byte,byte_tr)
add('ownership','byte-old-length.nl',byte.replace('usize(3) < len(s)','usize(3) < previous'),code='SPAN-ELEMENT-BOUNDS')
same = byte.replace('Some(fresh) => { release_heap(old); Delivery::Carry(fresh) }',
                    'Some(fresh) => { release_heap(fresh); Delivery::Carry(old) }')
same = same.replace('assert(actual == usize(1))','assert(actual == usize(5))').replace(
    'usize(3) < len(s)', 'usize(3) < previous').replace('assert(result == u8(59))','assert(result == u8(0))')
add('ownership','byte-same-region-old-length.nl',same,
    [byte_tr[0].replace('F1 F2','F2 F1'),*byte_tr[1:]])

public_domain = hosted/'domain/inputs'
for name,code in {
    'sealed-carry':None,'permit-returns':None,'permit-live-root':'P3-GOVERNED-ROOTS-LIVE',
    'permit-live-loan':'P3-REF-CONFLICT','unselected-missing-end':'P5-SCOPE-OBLIGATION',
    'holding-other-allocation':'P193-CALL-BACKING','holding-other-domain':'P193-CALL-DOMAIN',
    'multiple-arguments':'P8-SIGNATURE-PRECISION','non-unit-result':'P8-SIGNATURE-PRECISION',
}.items():
    preserved=('P8-SIGNATURE-PRECISION' if name in ('sealed-carry','permit-returns','permit-live-root','permit-live-loan')
               else code if name.startswith('holding-') or name in ('multiple-arguments','non-unit-result') else 'skip')
    add('domain',name+'.pank',public_domain/(name+'.pank'),
        None if code else [""] if name=='sealed-carry' else domain_trace, code, preserved)
sep=(public_domain/'permit-returns.pank').read_text().replace(
    '            let life = lifetime_domain();','            let spare = lifetime_domain();\n            let life = lifetime_domain();').replace(
    '            let vacant = loan_exclusive_read', '            finish_permit(Permit::Ready(spare));\n            let vacant = loan_exclusive_read')
assert sep==(public_domain/'separate-domain.pank').read_text()
add('domain','separate-domain-f.pank',sep,domain_trace,baseline='P8-SIGNATURE-PRECISION')
add('domain','live-root-ended-first-f.pank',
    sep.replace('Ready(spare)','Ready(SWAP)').replace('Ready(life)','Ready(spare)').replace('Ready(SWAP)','Ready(life)'),
    code='P3-GOVERNED-ROOTS-LIVE',baseline='P8-SIGNATURE-PRECISION')
observations=(hosted/'holding/github-step.raw.log').read_text().splitlines()
from re import search
found={}
for line in observations:
    if 'double-relay' in line and 'F_NATIVE' in line:
        match=search(r'F_NATIVE\s+double-relay\s+-O[02]\s+allocation-failure=(\d)\s+(.*)$',line)
        if match:
            found[int(match[1])]=match[2].strip()
if len(found)==3:
    records['inputs/ownership/double-relay.nl']['trace']=[found[n] for n in range(3)]
else:
    raise RuntimeError('expected three originally published Track F allocation traces')
typed = (src/'owner-continue/owner-typed-root-write.nl').read_text()
assert typed.count('assert(code == u8(13))') == 1
stale_write = typed.replace('assert(code == u8(13))',
    'let impossible = code + u8(243);\n            assert(impossible == u8(250))')
add('ownership','loop-use-old-copy-after-write.nl',stale_write,code='INTEGER-ARITHMETIC-OVERFLOW')
Path('oracle.json').write_text(json.dumps(records,indent=2)+'\n')
