from collections import defaultdict
import csv
import json
from pathlib import Path
import subprocess

def git(ref):
    return subprocess.check_output(['git','-C','public','show',ref])
def table(s):
    return list(csv.DictReader(s.splitlines(),delimiter='\t'))
def add(group, name, source, baseline, candidate, trace=None, origin='Track F, independent'):
    dest=Path('evidence/groups')/group/'inputs'
    dest.mkdir(parents=True,exist_ok=True)
    (dest/(name+'.nl')).write_bytes(source.encode() if isinstance(source,str) else source)
    cases[group][name]={'check':{'base':baseline,'head':candidate},'origin':origin}
    if trace is not None:
        cases[group][name]['trace']=trace

cases=defaultdict(dict)
repo='1262dcebdb18302bdf9ef4147f77d9d3fcee59fc'
advisor='608e9dc2d49c54ebcb0364cfce885d2bd3e151ad'
native='2238576e8b4386b52c3448eada306e732a638471:cycle27/p-owner-worlds/final'
root=Path('public-ref/cycle27_m')
pair_data=defaultdict(dict)
for row in table(git(native+'/reviewed-pair-native.tsv').decode()):
    if (row['compiler'],row['optimization'],row['sanitizer'])==('gcc-14','-O0','none'):
        pair_data[row['family'],row['input']][row['failed']]=row['trace']
def public_pair(group,family,name,baseline,candidate):
    origin=f'{advisor}:advisor-probes/compiler-c7881021/{family}/{name}.nl'
    original=git(origin)
    assert original==(root/f'advisor/{family}/{name}.nl').read_bytes()
    trace=pair_data.get((family,name)) if candidate==0 else None
    assert candidate or trace
    add(group,f'{family}-{name}',original,baseline,candidate,trace,origin)
for row in table((root/'observations/c788-pairs.tsv').read_text()):
    for family,key in [('own','ptr'),('heap','heap')]:
        public_pair('integrated',family,row['pair'],int(row[key+'_exit']),0 if row[key+'_expected']=='yes' else 3)
for family in ('own','heap'):
    for name in ('90_BAD_leak','91_BAD_double','92_BAD_assume'):
        public_pair('integrated',family,name,3,3)

def previous(rev,group,name):
    section=f'{rev}:groups/{group}'
    plan=json.loads(git(section+'/oracle.json'))[name]
    return git(section+f'/inputs/{name}.nl'),plan.get('trace'),section+f'/inputs/{name}.nl'

old='8be3c70adc6406c25615f7977afacd16d4f88bfe'
recent='7ad88760f0afd27b88a957286c4145975e92160a'
ledger_refs={
    '10_open_exchange.nl':(old,'multi','pub-10'),
    'inline-factory-terminal.pank':(old,'match','pub-09-inline'),
    '13_refused_by_value_flag.nl':(recent,'refuse','pub-13'),
    '06_helper_take.nl':(old,'take','pub-06'),
    'clause-18-1c-good.nl':(old,'held','pub-18-1c'),
    'two-outcomes-replace.pank':(old,'multi','pub-M-two-replace'),
    'direct-match.pank':(old,'match','pub-M-direct'),
    'runtime-refusal.pank':(recent,'refuse','pub-M-runtime'),
    'withdraw-old.pank':(old,'take','pub-M-withdraw'),
    'unentered-product.pank':(old,'held','pub-M-unentered'),
    'corrected-check-c17-split.pank':(recent,'refuse','pub-M-corrected'),
}
for row in table((root/'observations/c788-primary.tsv').read_text()):
    path=row['input']
    name=Path(path).name
    base=[int(row['CHECK']),int(row['C17'])]
    trace=None
    if name in ledger_refs:
        _,trace,_=previous(*ledger_refs[name])
    elif name!='check-accepts-c17-refuses.nl':
        size=1 if name=='09_open_function.nl' else 2
        trace=[f'A1:{size} F1',f'N1:{size}']
    source=(root/path).read_bytes()
    origin=f'{repo}:cycle27_m/{path}'
    if name=='check-accepts-c17-refuses.nl':
        origin=f'{advisor}:advisor-probes/compiler-c7881021/{name}'
        assert source==git(origin)
    add('integrated','ledger-'+Path(path).stem,source,base,0,trace,origin)

public_pair('if-owner','own','09_flag_ifelse',3,0)
public_pair('formal','own','14_unknown_flag',3,0)
for name in ('08_flag_first','16_early_reject','04_in_loop'):
    public_pair('loop','own',name,0,0)
for group, name in [('loop','return-after-end'),('loop','break-after-end'),('loop','outer-real-loan-return'),
                    ('loop','continue-with-live-owner')]:
    source,trace,origin=previous(recent,'loop',name)
    status=0 if trace else 3
    add(group,name,source,status,status,trace,origin)
for group, part, name in [('integrated','early','outer-real-loan-with-returns'),
                           ('integrated','refuse','other-actual-domain')]:
    source,trace,origin=previous(recent,part,name)
    add(group,name,source,3,0 if trace else 3,trace,origin)
source,_,origin=previous(old,'match','inline-return-one')
add('integrated','mixed-direct-match',source,3,3,origin=origin)
source,trace,origin=previous(old,'multi','three-exchange-reverse')
add('integrated','three-exchange-reverse',source,3,0,trace,origin)

own09=(root/'advisor/own/09_flag_ifelse.nl').read_text()
own14=(root/'advisor/own/14_unknown_flag.nl').read_text()
prefix=own14[:own14.index('fn try_put')]
probe='''fn probe() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(g) => {
            let OneBacking { allocation: token, raw: slot } = g;
            deallocate(token, slot);
            true
        },
    }
}

'''
factory=own09[:own09.index('fn main')]
outer_source=previous(recent,'early','outer-real-loan-with-returns')[0].decode()
outer=outer_source[outer_source.index('fn main'):]
outer=outer.replace('open_letter(u8(7))','open_letter(if (probe()) { u8(0) } else { u8(53) })')
outer=outer.replace('assert(ended == u8(0));','assert(ended == u8(0) || ended == u8(53));')
outer=outer.replace('open_letter(u8(53))','open_letter(u8(71))').replace('assert(kept == u8(53)','assert(kept == u8(71)')
ind09=factory+probe+outer
trace09={'0':'A1:1 A2:1 F2 A3:1 F3 F1','1':'N1:1','2':'A1:1 N2:1 A3:1 F3 A4:1 F4 F1',
         '2,3':'A1:1 N2:1 N3:1 A4:1 F4 F1','3':'A1:1 A2:1 F2 N3:1 F1',
         '2,4':'A1:1 N2:1 A3:1 F3 N4:1 F1','2,3,4':'A1:1 N2:1 N3:1 N4:1 F1'}
add('if-owner','runtime-skip-oom-with-outer-loan',ind09,3,0,trace09)
add('if-owner','distinct-nonowner-tag',own09.replace('Vacant, Sealed','Vacant, Another(u8), Sealed').replace(
    'Vacant => { u8(0) },','Vacant => { u8(0) },\n        Another(n) => { n },').replace(
    '{ Cabinet::Vacant } else { open_raw(v) }','{ Cabinet::Another(u8(19)) } else { open_raw(v) }').replace(
    'n == u8(5) || n == u8(0)','n == u8(5) || n == u8(0) || n == u8(19)'),3,3)
add('if-owner','drop-issued-owner',factory+'''fn main() -> unit {
    let ignored = open_letter(u8(39));
    unit
}
''',3,3)

func14='''fn route(full: bool, c: Cabinet, cookie: u8) -> Cabinet {
    assert(cookie == u8(219));
    if (full) { c } else { let n = close_letter(c); Cabinet::Vacant }
}
'''
main14='''fn main() -> unit {
    let full = probe();
    let c = open_letter(u8(53));
    let empty = route(full, Cabinet::Vacant, u8(219));
    assert(close_letter(empty) == u8(0));
    let d = route(full, c, u8(219));
    let after = open_letter(u8(71));
    let n = close_letter(after);
    let v = close_letter(d);
    assert(n == u8(71) || n == u8(0));
    assert(if (full) { v == u8(53) || v == u8(0) } else { v == u8(0) });
}
'''
ind14=prefix+probe+func14+main14
trace14={'0':'A1:1 F1 A2:1 A3:1 F3 F2','1':'N1:1 A2:1 F2 A3:1 F3',
         '2':'A1:1 F1 N2:1 A3:1 F3','3':'A1:1 F1 A2:1 N3:1 F2','1,2':'N1:1 N2:1 A3:1 F3',
         '1,3':'N1:1 A2:1 F2 N3:1','2,3':'A1:1 F1 N2:1 N3:1','1,2,3':'N1:1 N2:1 N3:1'}
add('formal','runtime-actual-and-terminal-result',ind14,3,0,trace14)
add('formal','wrong-actual-position',ind14.replace('route(full, c, u8(219))','route(c, full, u8(219))'),3,3)
add('formal','double-terminal',ind14.replace('let v = close_letter(d);','let v = close_letter(d);\n    let again = close_letter(d);'),3,3)
add('formal','lost-original-owner',ind14.replace('let n = close_letter(c); Cabinet::Vacant','Cabinet::Vacant'),3,3)

loop_func='''fn route(full: bool, c: Cabinet, cookie: u8) -> Cabinet {
    assert(cookie == u8(219));
    loop (i = u8(0)) {
        if (i == u8(0)) { continue(i + u8(1)); }
        else {
            if (full) { return c; } else { break unit; };
        };
    };
    let n = close_letter(c);
    Cabinet::Vacant
}
'''
loop_code=prefix+probe+loop_func+main14
add('loop','return-original-formal-after-continue',loop_code,0,0,trace14)
add('loop','loop-exit-loses-formal',loop_code.replace('return c;', 'return Cabinet::Vacant;'),3,3)
add('loop','loop-exit-replaces-owner',loop_code.replace(
    'return c;', 'let ended = close_letter(c); return open_letter(u8(61));'),3,3)
early_loop=own09.replace('fn open_letter(v: u8) -> Cabinet { if (v == u8(0)) { Cabinet::Vacant } else { open_raw(v) } }','''fn open_letter(v: u8) -> Cabinet {
    if (v == u8(1)) { return Cabinet::Vacant; } else { unit };
    loop (i = u8(0)) {
        if (i == u8(0)) { continue(i + u8(1)); } else {
            if (v == u8(0)) { return Cabinet::Vacant; } else { break unit; };
        };
    };
    open_raw(v)
}''')
add('loop','early-allocation-with-loop-return',early_loop,0,3)
for original in ('runtime-skip-oom-with-outer-loan', 'runtime-actual-and-terminal-result', 'double-terminal'):
    group='if-owner' if original.startswith('runtime-skip') else 'formal'
    plan=cases[group][original]
    source=Path('evidence/groups',group,'inputs',original+'.nl').read_bytes()
    add('integrated',original,source,plan['check']['base'],plan['check']['head'],plan.get('trace'))
for group, plans in cases.items():
    out=Path('evidence/groups')/group
    (out/'oracle.json').write_text(json.dumps(plans,indent=2)+'\n')
