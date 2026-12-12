from pathlib import Path
from hashlib import sha256
from itertools import product
import json
d = Path(__file__).resolve().parent
out = d/'first'
out.mkdir()
cases={}
def save(name,source,expected):
    p=out/(name+'.nl')
    p.write_text(source)
    cases[name]=dict(bytes=p.stat().st_size,sha256=sha256(p.read_bytes()).hexdigest(),expect=expected)
for pos, distinct, idx, explicit in product((0,1),repeat=4):
    names=['left','right']
    selected,other=names[pos],names[1-pos]
    fields=['mode','limit']
    slot=fields[idx]
    nextval=['u8(156)','usize(6197)'][idx]
    tail='return '+selected+';' if explicit else selected
    opt='    let backup = Preset{mode: u8(87), limit: usize(8273)};\n' if distinct else ''
    reread='    let backup_mode = backup@mode;\n    let backup_limit = backup@limit;\n' if distinct else ''
    arg='backup' if distinct else 'origin'
    src=f'''struct Preset {{ mode: u8, limit: usize }}

fn revise(left: Preset, right: Preset) -> Preset {{
    let prior = loan_write({selected}@{slot}) {{ |cell| let displaced = replace(cell, {nextval}); displaced }};
    let old_copy = prior;
    let baseline_mode = {other}@mode;
    let baseline_limit = {other}@limit;
    {tail}
}}

fn main() -> unit {{
    let origin = Preset{{limit: usize(4109), mode: u8(43)}};
{opt}    let revised = revise(origin, {arg});
    let result_mode = revised@mode;
    let result_limit = revised@limit;
    let source_mode = origin@mode;
    let source_limit = origin@limit;
{reread}    unit
}}
'''
    a=[43,4109]
    b=[87,8273] if distinct else a
    args=[a,b]
    result=args[pos].copy()
    result[idx]=[156,6197][idx]
    name=f'formal{pos}-'+('different' if distinct else 'same')+f'-{slot}-'+('return' if explicit else 'tail')
    expected={'actuals':args,'separate_places':True,'selected':pos,'change':[idx,args[pos][idx],result[idx]],'loan_closed':True,'untouched':args[1-pos],'returned':result,'caller_originals':args[:1+distinct]}
    save(name,src,expected)
    if distinct and not idx and not explicit:
        wrong=src.replace('fn revise','struct Mirror { mode: u8, limit: usize }\n\nfn revise').replace(('backup' if pos else 'origin')+' = Preset{',('backup' if pos else 'origin')+' = Mirror{')
        save(f'nominal{pos}',wrong,'CHECK 3 P3-TYPE-MISMATCH, zero stdout, preserve existing/absent')
    if not distinct and not idx and not explicit:
        escape=src.replace('let displaced = replace(cell, u8(156)); displaced','let displaced = replace(cell, u8(156)); cell')
        save(f'escape{pos}',escape,'CHECK 3 P8-EXIT-DEPENDENCY, zero stdout, preserve existing/absent')
save('one-control',(d/'source/tests/p2155/source/result-and-replace.nl').read_text(),{'change':[1,194,203],'returned':[71,203],'original':[71,194]})
(out/'oracle.json').write_text(json.dumps(cases,sort_keys=True,indent=2)+'\n')
(out/'SHA256SUMS').write_text(''.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in sorted(out.iterdir())))
