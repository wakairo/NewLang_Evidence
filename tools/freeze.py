from pathlib import Path
import subprocess
import json

root=Path('evidence')
old=root/'groups'
p=json.loads((root/'previous-oracle.json').read_text())
loop_trace={'0':'A1:1 F1 A2:1 F2 A3:1 F3','1':'N1:1','2':'A1:1 F1 N2:1','3':'A1:1 F1 A2:1 F2 N3:1'}
for name in ('public-h06','public-h17'):
    p[name]['check']['head']=0
    p[name]['first'].pop('head')
    p[name]['trace']=loop_trace
(old/'oracle.json').write_text(json.dumps(p,indent=2)+'\n')
orig=dict()
q={}
area=root/'extras'

def add(case, source, accept, trace=None, origin='Track F independent'):
    text=source if isinstance(source,bytes) else source.encode()
    (area/'inputs'/(case+'.nl')).write_bytes(text)
    q[case]={'check':{'base':3,'head':0 if accept else 3},'origin':origin}
    if trace is not None:
        q[case]['trace']=trace

c='d840e66a4e5b9f256e387f26b43e4cfabb969549'
path='cycle29/c/ledger/public-extensions/m1-copy-result.nl'
published=subprocess.check_output(['git','-C','public','show',f'{c}:{path}'])
both={'0':'A1:1 A2:1 F1 F2','1':'N1:1 A2:1 F2','2':'A1:1 N2:1 F1','1,2':'N1:1 N2:1'}
add('public-closed',published,True,both,f'{c}:{path}')
pub=published.decode()
copy_leak=pub.replace('    let right = close_letter(second);\n    if (left > limit) { return Closed { first: right, second: left }; } else { unit };',
'''    if (left > limit) { return Closed { first: u8(0), second: left }; } else { unit };
    let right = close_letter(second);''')
assert copy_leak!=pub
add('copy-early-leaves-second',copy_leak,False)
add('copy-tail-leaves-second',pub.replace('let right = close_letter(second);','let right = u8(0);'),False)

mixed=(old/'inputs/two-nominal-layouts-early-and-normal.nl').read_text()
mixed=mixed.replace('fn dispose(mode: bool, a: Cabinet, cookie: u8, b: Crate) -> u8 {',
                    'struct Closed { first: u8, second: u8 }\nfn dispose(mode: bool, a: Cabinet, cookie: u8, b: Crate) -> Closed {')
mixed=mixed.replace('        return second;','        return Closed { first: second, second: first };')
mixed=mixed.replace('    first\n}', '    Closed { first: first, second: second }\n}')
mixed=mixed.replace('    if (mode) { assert(result == u8(93) || result == u8(0)); }\n    else { assert(result == u8(17) || result == u8(0)); }',
'''    let first = result@first;
    let second = result@second;
    if (mode) {
        assert(first == u8(93) || first == u8(0));
        assert(second == u8(17) || second == u8(0));
    } else {
        assert(first == u8(17) || first == u8(0));
        assert(second == u8(93) || second == u8(0));
    }''')
add('closed-copy-distinct-layouts-and-exits',mixed,True,p['two-nominal-layouts-early-and-normal']['trace'])
add('closed-copy-one-owner-left-live',mixed.replace('        let first = close_letter(a);','        let first = u8(0);',1),False)

for name in ('h06','h17'):
    source=(old/'inputs'/f'public-{name}.nl').read_text()
    close='let v = close_letter(Cabinet::Sealed(claim));'
    raw=source.replace(close,close+' assert(v == i);')
    add(name+'-success-payload',raw,True,loop_trace)
    add(name+'-continue-leaks-source',source.replace(close+' ',''),False)
    modified=raw.replace('continue(i + u8(1));',
        'if (i == u8(1)) { '+('return true;' if name=='h06' else 'break i;')+
        ' } else { continue(i + u8(1)); };')
    trace={'0':'A1:1 F1 A2:1 F2','1':'N1:1','2':'A1:1 F1 N2:1'}
    add(name+'-owned-arm-early-after-close',modified,True,trace)
    early=source.replace(close+' continue(i + u8(1));',
                         ('return true;' if name=='h06' else 'break i;'))
    add(name+'-owned-arm-early-leaks',early,False)
(area/'oracle.json').write_text(json.dumps(q,indent=2)+'\n')
