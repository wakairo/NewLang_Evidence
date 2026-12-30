import json
from pathlib import Path
import subprocess

old='8be3c70adc6406c25615f7977afacd16d4f88bfe'
m='9c9581d66e2711dcf87f58f6e26dd9ed2c8d765e'
controls={}
def remote(version,path):
    return subprocess.check_output(['git','-C','published','show',f'{version}:{path}'])
def add(name,source,base,head,trace=None,origin='Track F independent'):
    if isinstance(source,str):
        source=source.encode()
    Path('evidence/groups/inputs',name+'.nl').write_bytes(source)
    controls[name]={'check':{'base':base,'head':head},'origin':origin}
    if trace is not None:
        controls[name]['trace']=trace

path='cycle27_m/supplement/inline-return-one.nl'
original=remote(m,path)
assert original==remote(old,'groups/match/inputs/inline-return-one.nl')
add('original-full-return',original,3,0,['A1:2 F1','N1:2'],f'{m}:{path}')
controls['original-full-return']['first']={'base':'CUSTODY-MATCH-CONTINUATION'}
stock=json.loads(remote(old,'groups/match/oracle.json'))
for name,plan in stock.items():
    if name=='inline-return-one':
        continue
    path=f'groups/match/inputs/{name}.nl'
    accepted=plan['check']['head']
    add(name,remote(old,path),accepted,accepted,plan.get('trace'),f'{old}:{path}')

source=original.decode()
prefix = source[:source.index('fn run')]
full_before='''            let Ticket { region, memory, target } = ticket;
            let observed = loan_read(region) { |stable|
                read(ref_from_ptr(read, target, stable))
            };
            let restored = loan_exclusive_read(region) { |ending| destroy(target, ending) };
            let raw = erase_slot<Record>(restored);
            finalize_domain(region);
            deallocate(memory, raw);
'''
def write(val,indent='    ',expect=9):
    return f'{indent}let previous = replace(dest, u8({val}));\n{indent}assert(previous == u8({expect}));\n'

def driver(first_val,first_state,second_val,second_state):
    return f'''fn main() -> unit {{
    let state = u8(9);
    let observed = loan_write(state) {{ |out| run(u8(101), out) }};
    assert((observed == u8({first_val}) && state == u8({first_state})) ||
           (observed == u8({second_val}) && state == u8({second_state})));
}}
'''

trace=['A1:2 F1','N1:2']
full_return=prefix+'''fn run(mark: u8, dest: ref<write,u8>) -> u8 {
    let result = match issue(mark) {
        Empty => { u8(14) },
        Full(ticket) => {
'''+full_before+write(71,'            ')+'''            return observed@key;
        },
    };
'''+write(22)+'''    assert(result == u8(14));
    result
}
'''+driver(101,71,14,22)
add('full-return-outer-write',full_return,3,0,trace)

empty_return=prefix+'''fn run(mark: u8, dest: ref<write,u8>) -> u8 {
    let result = match issue(mark) {
        Empty => {
'''+write(41,'            ')+'''            return u8(11);
        },
        Full(ticket) => {
'''+full_before+'''            observed@key
        },
    };
'''+write(52)+'''    assert(result == mark);
    result
}
'''+driver(11,41,101,52)
add('empty-return-outer-write',empty_return,3,0,trace)

probe='''fn allocate_flag() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(grant) => {
            let OneBacking { allocation: token, raw: area } = grant;
            deallocate(token, area);
            true
        },
    }
}

'''
nested=empty_return[:empty_return.index('fn main')].replace('dest: ref<write,u8>)','dest: ref<write,u8>, early: bool)')
nested=nested.replace('            observed@key\n','''            if (early) {
'''+write(61,'                ')+'''                return u8(33);
            } else { unit };
            observed@key
''')
nested_main='''fn main() -> unit {
    let early = allocate_flag();
    let state = u8(9);
    let observed = loan_write(state) { |out| run(u8(101), out, early) };
    let empty = observed == u8(11) && state == u8(41);
    let inner_return = early && observed == u8(33) && state == u8(61);
    let normal = !early && observed == u8(101) && state == u8(52);
    assert(empty || inner_return || normal);
}
'''
nested=nested.replace('fn run(',probe+'fn run(')
nested_trace={'0':'A1:1 F1 A2:2 F2','1':'N1:1 A2:2 F2','2':'A1:1 F1 N2:2','1,2':'N1:1 N2:2'}
add('nested-return-in-normally-continuing-arm',nested+nested_main,3,0,nested_trace)

loan_main='''fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(outside) => {
            let OneBacking { allocation: memory, raw } = outside;
            let home = into_slot<u8>(raw);
            let lifetime = lifetime_domain();
            let ptr_outer = loan_read(lifetime) { |stable| initialize(home, u8(203), stable) };
            let state = u8(9);
            let still_live = loan_read(lifetime) { |stable|
                let before = ref_from_ptr(read, ptr_outer, stable);
                let early = allocate_flag();
                let got = loan_write(state) { |dest| run(u8(101), dest, early) };
                let vacant = got == u8(11) && state == u8(41);
                let early_full = early && got == u8(33) && state == u8(61);
                let normal_full = !early && got == u8(101) && state == u8(52);
                assert(vacant || early_full || normal_full);
                read(before)
            };
            assert(still_live == u8(203));
            let rest = loan_exclusive_read(lifetime) { |ending| destroy(ptr_outer, ending) };
            let storage = erase_slot<u8>(rest);
            finalize_domain(lifetime);
            deallocate(memory, storage)
        },
    }
}
'''
loan_trace={'0':'A1:1 A2:1 F2 A3:2 F3 F1','1':'N1:1','2':'A1:1 N2:1 A3:2 F3 F1',
            '3':'A1:1 A2:1 F2 N3:2 F1','2,3':'A1:1 N2:1 N3:2 F1'}
add('outer-owned-storage-live-read-loan',nested+loan_main,3,0,loan_trace)

drop = full_return.replace(full_before, '')
drop = drop.replace('return observed@key;', 'return mark;')
add('leak-on-early-full-return',drop,3,3)
add('leak-domain-on-early-full-return',full_return.replace('            finalize_domain(region);\n','',1),3,3)
nested_drop=nested.replace('            deallocate(memory, raw);\n            if (early)', '            if (early)').replace(
    '            } else { unit };\n            observed@key','            } else { unit };\n            deallocate(memory, raw);\n            observed@key')
assert nested_drop!=nested
add('leak-on-inner-return',nested_drop+nested_main,3,3)

def arithmetic(normal_store,early_store):
    old='''fn main() -> unit {
    let state = u8(0);
    let answer = loan_write(state) { |out| choose(out) };
    assert(answer == u8(7) || answer == u8(31));
}
'''
    body=f'''fn choose(dest: ref<write,u8>) -> u8 {{
    let ignored = match issue(u8(101)) {{
        Empty => {{
            let displaced = replace(dest, u8({early_store}));
            return u8(31);
        }},
        Full(ticket) => {{
{full_before}            {normal_store}
            observed@key
        }},
    }};
    let divisor = replace(dest, u8(21));
    u8(21) / divisor
}}
'''
    return prefix+body+old

add('divisor-written-on-normal-arm',arithmetic('let displaced = replace(dest, u8(3));',0),3,0,trace)
add('divisor-written-only-on-return',arithmetic('',3),3,3)
Path('evidence/groups/oracle.json').write_text(json.dumps(controls,indent=2)+'\n')
