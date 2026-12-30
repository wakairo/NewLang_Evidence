import csv
import hashlib
import json
from pathlib import Path
import subprocess

area=Path('evidence/groups')
public='75054a6e84854054a91eb7cb97f6f9033a369ffb'
anchor='advisor-probes/compiler-0a4864c9'
plans={}

def archived(path):
    return subprocess.check_output(['git','-C','public','show',f'{public}:{path}'])
def add(name,text,base,result,trace=None,origin='Track F independent',diagnostics=None):
    content=text if isinstance(text,bytes) else text.encode()
    (area/'inputs'/(name+'.nl')).write_bytes(content)
    p={'check':{'base':base,'head':result},'origin':origin}
    if trace is not None:
        p['trace']=trace
    if diagnostics:
        p['first']=diagnostics
    plans[name]=p

double={'0':'A1:1 A2:1 F1 F2','1':'N1:1 A2:1 F2','2':'A1:1 N2:1 F1','1,2':'N1:1 N2:1'}
for item in csv.DictReader(Path('evidence/public-nine.tsv').read_text().splitlines(),delimiter='\t'):
    name=item['id']
    source=item['public_source'].split('/'+public+'/',1)[1]
    frozen=archived(source)
    assert hashlib.sha256(frozen).hexdigest()==item['sha256']
    expected=item['check_first_code']
    add('public-'+name,frozen,3,0 if name=='m1' else 3,double if name=='m1' else None,
        f'{public}:{source}',{'base':expected,**({'head':expected} if name!='m1' else {})})
base=archived(f'{anchor}/held-out/own/m1_two_params_close_both.nl').decode()
p4=f'{anchor}/follow-up/own/p4_close_two_owner_known.nl'
add('public-p4-known-empty',archived(p4),3,0,['A1:1 F1','N1:1'],f'{public}:{p4}')

start=base[:base.index('fn close_two')]
close='''fn close_two(left: Cabinet, cookie: u8, right: Cabinet, request_left: bool) -> u8 {
    assert(cookie == u8(211));
    let x = close_letter(left);
    let y = close_letter(right);
    assert(x == u8(17) || x == u8(0));
    assert(y == u8(93) || y == u8(0));
    if (request_left) { return x; } else { unit };
    y
}
'''
same_main='''fn main() -> unit {
    let left = open_letter(u8(17));
    let right = open_letter(u8(93));
    let got = close_two(left, u8(211), right, true);
    assert(got == u8(17) || got == u8(0));
    let zero = close_two(Cabinet::Vacant, u8(211), Cabinet::Vacant, false);
    assert(zero == u8(0))
}
'''
same=start+close+same_main
add('two-distinct-values-and-copy',same,3,0,double)
add('wrong-type-between-formals',same.replace('close_two(left, u8(211), right, true)','close_two(u8(211), left, right, true)'),3,3)
add('two-formals-same-old-owner',same.replace('close_two(left, u8(211), right, true)','close_two(left, u8(211), left, true)'),3,3)
add('double-close-in-callee',same.replace('let y = close_letter(right);','let y = close_letter(right); let again = close_letter(right);'),3,3)
add('early-exit-leaves-second-owner',same.replace('    let y = close_letter(right);','    if (request_left) { return x; } else { unit };\n    let y = close_letter(right);').replace('    if (request_left) { return x; } else { unit };\n    y','    y'),3,3)
add('ordinary-exit-leaves-second-owner',same.replace('    let y = close_letter(right);','    if (request_left) { let y = close_letter(right); return x; } else { unit };').replace('    assert(y == u8(93) || y == u8(0));\n    if (request_left) { return x; } else { unit };\n    y','    x'),3,3)

right=start.replace('Letter','Wide').replace('Claim','Bundle').replace('Cabinet','Crate').replace('letter','wide').replace(
    'struct Wide { seal: u8 }','struct Wide { seal: u8, stamp: u8 }').replace(
    'Wide { seal: v }','Wide { seal: v, stamp: u8(201) }').replace(
    'sum Crate { Vacant, Sealed(Bundle), }','sum Crate { Sealed(Bundle), Vacant, }')
fork='''fn runtime_flag() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            true
        },
    }
}

fn dispose(mode: bool, a: Cabinet, cookie: u8, b: Crate) -> u8 {
    assert(cookie == u8(211));
    if (mode) {
        let second = close_wide(b);
        let first = close_letter(a);
        assert(first == u8(17) || first == u8(0));
        assert(second == u8(93) || second == u8(0));
        return second;
    } else { unit };
    let first = close_letter(a);
    let second = close_wide(b);
    assert(first == u8(17) || first == u8(0));
    assert(second == u8(93) || second == u8(0));
    first
}
fn main() -> unit {
    let mode = runtime_flag();
    let left = open_letter(u8(17));
    let right = open_wide(u8(93));
    let result = dispose(mode, left, u8(211), right);
    if (mode) { assert(result == u8(93) || result == u8(0)); }
    else { assert(result == u8(17) || result == u8(0)); }
}
'''
mix=start+right+fork
mixed_trace={'0':'A1:1 F1 A2:1 A3:2 F3 F2','1':'N1:1 A2:1 A3:2 F2 F3',
             '2':'A1:1 F1 N2:1 A3:2 F3','3':'A1:1 F1 A2:1 N3:2 F2',
             '1,2':'N1:1 N2:1 A3:2 F3','1,3':'N1:1 A2:1 N3:2 F2',
             '2,3':'A1:1 F1 N2:1 N3:2','1,2,3':'N1:1 N2:1 N3:2'}
add('two-nominal-layouts-early-and-normal',mix,3,0,mixed_trace)
add('wrong-nominal-owner-order',mix.replace('dispose(mode, left, u8(211), right)','dispose(mode, right, u8(211), left)'),3,3)
bad=mix.replace('        let second = close_wide(b);\n        let first = close_letter(a);',
                '        let second = close_wide(b);\n        let first = u8(0);')
add('missed-first-on-early-exit',bad,3,3)

(area/'oracle.json').write_text(json.dumps(plans,indent=2)+'\n')
