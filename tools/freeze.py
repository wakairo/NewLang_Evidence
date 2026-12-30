import json
from pathlib import Path
import subprocess

rev='75054a6e84854054a91eb7cb97f6f9033a369ffb'
area=Path('evidence/groups')
plans={}

def save(name,source,base,head,trace=None,origin='Track F independent',first=None):
    (area/'inputs'/(name+'.nl')).write_bytes(source if isinstance(source,bytes) else source.encode())
    plans[name]={'check':{'base':base,'head':head},'origin':origin}
    if trace is not None:
        plans[name]['trace']=trace
    if first:
        plans[name]['first']=first

def get(path):
    return subprocess.check_output(['git','-C','public','show',f'{rev}:{path}'])

stocks={}
for family in ('own','heap'):
    for name in ('u1_unentered_arm_calls_function','u2_unentered_arm_direct_claim_function','u3_known_sealed_same_match'):
        key=family+'-'+name
        path=f'advisor-probes/compiler-0a4864c9/unentered-arm/{family}/{name}.nl'
        text=get(path)
        stocks[key]=text.decode()
        trace=[''] if name.startswith(('u1','u2')) else (['A1:1 F1','N1:1'] if family=='own' else ['A1:4x1 F1','N1:4x1'])
        save(key,text,3 if family=='own' and not name.startswith('u3') else 0,0,trace,f'{rev}:{path}')

own=stocks['own-u1_unentered_arm_calls_function']
heap=stocks['heap-u1_unentered_arm_calls_function']
open_main=own[:own.index('fn main')]
close_inline=own[own.index('            let Claim'):own.index('            letter@seal')].replace('            ','        ',1)
close_inline='\n'.join(line.strip() for line in close_inline.splitlines())
direct=own.replace('let n = close_letter(Cabinet::Sealed(claim)); unit',
    close_inline.replace('let letter =','let observed =')+'\n        unit')
save('inline-owner-closed-in-discarded-arm',direct,0,0,[''])
save('unentered-wrong-actual-type',own.replace('close_letter(Cabinet::Sealed(claim))','close_letter(claim)'),
     3,3,first={'head':'P3-TYPE-MISMATCH'})
save('unentered-missing-root-and-backing',own.replace('let n = close_letter(Cabinet::Sealed(claim)); unit','unit'),
     3,3,first={'head':'P5-SCOPE-OBLIGATION'})
save('unentered-double-use',own.replace('let n = close_letter(Cabinet::Sealed(claim)); unit',
     'let n = close_letter(Cabinet::Sealed(claim)); let again = close_letter(Cabinet::Sealed(claim)); unit'),
     3,3,first={'head':'P3-USE-AFTER-CONSUME'})
save('heap-unentered-missing-data',heap.replace('let n = close_letter(Cabinet::Sealed(claim)); unit','unit'),3,3)

active=own.replace('let c = Cabinet::Vacant;','let c = open_letter(u8(89));').replace(
    'let n = close_letter(Cabinet::Sealed(claim)); unit',
    'let n = close_letter(Cabinet::Sealed(claim)); assert(n == u8(89))')
save('reached-owner-helper-with-mark',active,0,0,['A1:1 F1','N1:1'])
save('reached-heap-helper-with-mark',heap.replace('let c = Cabinet::Vacant;', 'let c = open_letter(u8(89));').replace(
    'let n = close_letter(Cabinet::Sealed(claim)); unit',
    'let n = close_letter(Cabinet::Sealed(claim)); assert(n == u8(89))'),
    0,0,['A1:4x1 F1','N1:4x1'])

outside=open_main+'''fn main() -> unit {
    match open_letter(u8(73)) {
        Vacant => { unit },
        Sealed(outer) => {
            let Claim { root: original_root, room: original_room, rule: original_domain } = outer;
            let state = u8(3);
            let fixed = Cabinet::Vacant;
            match fixed {
                Vacant => { unit },
                Sealed(hypothetical) => {
                    let seen = close_letter(Cabinet::Sealed(hypothetical));
                    let prev = loan_write(state) { |w| replace(w, u8(0)) };
                    unit
                },
            };
            let original = Claim { root: original_root, room: original_room, rule: original_domain };
            let ended = close_letter(Cabinet::Sealed(original));
            assert(ended == u8(73));
            let result = u8(21) / state;
            assert(result == u8(7))
        },
    }
}
'''
save('outer-owner-and-forgotten-write',outside,3,0,['A1:1 F1','N1:1'])
bad=outside.replace('let seen = close_letter(Cabinet::Sealed(hypothetical));','''let Claim { root: wrong_root, room: ghost_room, rule: ghost_domain } = hypothetical;
                    let bad = loan_read(original_domain) { |permission| read(ref_from_ptr(read, wrong_root, permission)) };
                    let owned = Claim { root: wrong_root, room: ghost_room, rule: ghost_domain };
                    let seen = close_letter(Cabinet::Sealed(owned));''')
save('unentered-cannot-use-outer-domain',bad,3,3)
write=outside.replace('let state = u8(3);','let state = u8(0);').replace('replace(w, u8(0))','replace(w, u8(3))')
save('unentered-write-cannot-justify-division',write,3,3,first={'head':'INTEGER-ARITHMETIC-PRECISION'})

nested=own.replace('let n = close_letter(Cabinet::Sealed(claim)); unit',
    'let rebuilt = Cabinet::Sealed(claim);\n        match rebuilt { Vacant => { unit }, Sealed(nested) => { let v = close_letter(Cabinet::Sealed(nested)); unit }, }')
save('nested-known-owner-in-discarded-arm',nested,3,0,[''])
(area/'oracle.json').write_text(json.dumps(plans,indent=2)+'\n')
