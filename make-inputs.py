"""Create the F witness inputs from immutable cited materials and fresh controls."""
import json
from pathlib import Path
import subprocess

source = Path('../public-cases/advisor-probes/compiler-569d7452/controls')
cases = {}
def add(name, code, base, head, trace=None, first=None):
    path=Path('inputs')/(name + '.nl')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(code if isinstance(code, bytes) else code.encode())
    row={'check':{'base':base,'head':head}}
    if trace is not None:
        row['trace']=trace
    if first is not None:
        row['first']=first
    cases[name]=row

for name in ('e2','e3','e_relay3'):
    add('published-'+name,(source/(name+'.nl')).read_bytes(),3,0,[''],
        {'base':'P3-DEAD-DOMAIN'})
header='sum Pass { Empty, Left(LifetimeDomain), Right(LifetimeDomain), }\n'
basic=header+'''fn main() -> unit {
    let a = lifetime_domain();
    let ticket = Pass::Left(a);
    match ticket {
        Empty => { unit },
        Left(here) => { finalize_domain(here) },
        Right(other) => { finalize_domain(other) },
    }
}
'''
for name,pat,rep in (
    ('inactive-wrong-type','finalize_domain(other)','finalize_domain(u8(7))'),
    ('inactive-leak','finalize_domain(other)','unit'),
    ('inactive-double-finalize','finalize_domain(other)','finalize_domain(other); finalize_domain(other)'),
    ('inactive-discard','Right(other) => { finalize_domain(other) }','Right(_) => { unit }'),
    ('missing-arm','        Right(other) => { finalize_domain(other) },\n',''),
    ('duplicate-arm','        Right(other) => { finalize_domain(other) },',
        '        Right(other) => { finalize_domain(other) },\n        Right(pair) => { finalize_domain(pair) },'),
    ('active-double-finalize','finalize_domain(here)','finalize_domain(here); finalize_domain(here)'),
    ('active-leak','finalize_domain(here)','unit'),
):
    assert basic.count(pat)==1
    add(name,basic.replace(pat,rep),3,3)

add('reached-right',basic.replace('Pass::Left(a)','Pass::Right(a)'),3,0,[''])
add('reached-empty',basic.replace('    let a = lifetime_domain();\n','').replace('Pass::Left(a)','Pass::Empty'),3,0,[''])
add('concrete-double-use',basic.replace('let ticket = Pass::Left(a);','finalize_domain(a);\n    let ticket = Pass::Left(a);'),3,3)
direct=basic.replace('fn main()', 'fn local()')+'\nfn main() -> unit { local() }\n'
add('direct-call-known-match',direct,3,0,[''])
outer=basic.replace('    let a = lifetime_domain();','    let kept = lifetime_domain();\n    let a = lifetime_domain();')
outer=outer.replace('Empty => { unit }','Empty => { finalize_domain(kept) }')
outer=outer.replace('    }\n}','    };\n    finalize_domain(kept)\n}')
add('outer-domain-retained',outer,3,0,[''])

alloc=header+'''fn witness(mark: u8) -> u8 {
    match try_allocate_one<u8>() {
        None => { u8(0) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            mark
        },
    }
}

fn exercise_left() -> u8 {
    let t = Pass::Left(lifetime_domain());
    match t {
        Empty => { witness(u8(17)) },
        Left(left) => { finalize_domain(left); witness(u8(31)) },
        Right(right) => {
            finalize_domain(right);
            let fresh = lifetime_domain();
            finalize_domain(fresh);
            witness(u8(41))
        },
    }
}
fn exercise_right() -> u8 {
    let t = Pass::Right(lifetime_domain());
    match t {
        Right(right) => { finalize_domain(right); witness(u8(43)) },
        Empty => { witness(u8(12)) },
        Left(left) => { finalize_domain(left); witness(u8(33)) },
    }
}
fn exercise_empty() -> u8 {
    let t = Pass::Empty;
    match t {
        Left(left) => { finalize_domain(left); witness(u8(53)) },
        Empty => { witness(u8(63)) },
        Right(right) => { finalize_domain(right); witness(u8(73)) },
    }
}
fn main() -> unit {
    let a = exercise_left();
    let b = exercise_right();
    let c = exercise_empty();
    assert(a == u8(31) || a == u8(0));
    assert(b == u8(43) || b == u8(0));
    assert(c == u8(63) || c == u8(0))
}
'''
all_trace=['A1:1 F1 A2:1 F2 A3:1 F3','N1:1 A2:1 F2 A3:1 F3',
           'A1:1 F1 N2:1 A3:1 F3','A1:1 F1 A2:1 F2 N3:1']
add('all-variants-allocation-exits',alloc,3,0,all_trace)

root=header+'''fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let slot = into_slot<u8>(raw);
            let life = lifetime_domain();
            let address = loan_read(life) { |s| initialize(slot, u8(97), s) };
            let value = loan_read(life) { |s| let p = ref_from_ptr(read, address, s); read(p) };
            assert(value == u8(97));
            let hole = loan_exclusive_read(life) { |ending| destroy(address, ending) };
            let vacant = erase_slot<u8>(hole);
            let t = Pass::Left(life);
            match t {
                Left(left) => { finalize_domain(left) },
                Empty => { unit },
                Right(right) => { finalize_domain(right) },
            };
            deallocate(allocation, vacant)
        },
    }
}
'''
add('two-payload-endroot-first',root,3,0,['A1:1 F1','N1:1'])
start=root.index('            let hole =')
stop=root.index('            let t =',start)
end=root.index('            deallocate',stop)
add('two-payload-live-root',root[:start]+root[stop:end]+root[start:stop]+root[end:],3,3,
    first={'head':'P3-GOVERNED-ROOTS-LIVE'})

tr=['A1:1 F1','N1:1']
old='685fbc51ff8776590701c2e86f87bf6fafa88056'
for name,b,h,trace,first in (
    ('permit-returns',0,0,tr,None),('permit-live-root',3,3,None,'P3-GOVERNED-ROOTS-LIVE'),
    ('permit-live-loan',3,3,None,'P3-REF-CONFLICT'),
    ('separate-domain-f',0,0,tr,None),
    ('live-root-ended-first-f',3,3,None,'P3-GOVERNED-ROOTS-LIVE'),
    ('unselected-missing-end',3,3,None,'P5-SCOPE-OBLIGATION'),
    ('holding-other-domain',3,3,None,'P193-CALL-DOMAIN'),
    ('holding-other-allocation',3,3,None,'P193-CALL-BACKING'),
    ('multiple-arguments',3,3,None,'P8-SIGNATURE-PRECISION'),
    ('non-unit-result',3,3,None,'P8-SIGNATURE-PRECISION'),
):
    text=subprocess.check_output(['git','-C','../public','show',f'{old}:inputs/domain/{name}.pank'])
    add('previous-'+name,text,b,h,trace,{'base':first,'head':first} if first else None)

Path('oracle.json').write_text(json.dumps(cases,indent=2)+'\n')
