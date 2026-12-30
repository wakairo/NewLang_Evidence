from pathlib import Path
import json

variants={
    'wrong-actual-position-corrected': ('route(full, c, u8(219))','route(c, full, u8(219))'),
    'double-terminal-corrected': ('let v = close_letter(d);','let v = close_letter(d);\n    let again = close_letter(d);'),
    'lost-original-owner-corrected': ('let n = close_letter(c); Cabinet::Vacant','Cabinet::Vacant'),
}
for group in ('formal','integrated'):
    path=Path('evidence/followup')/group
    valid=(path/'inputs/runtime-actual-corrected.nl').read_text()
    oracle=path/'oracle.json'
    plan=json.loads(oracle.read_text())
    for name, (old,new) in variants.items():
        assert valid.count(old)==1
        (path/'inputs'/(name+'.nl')).write_text(valid.replace(old,new))
        plan[name]={'check':{'base':3,'head':3},'origin':'Track F independent; only named change from runtime-actual-corrected'}
    oracle.write_text(json.dumps(plan,indent=2)+'\n')
