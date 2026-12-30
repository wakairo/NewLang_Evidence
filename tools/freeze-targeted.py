import json
from pathlib import Path

area=Path('evidence/targeted')
(area/'inputs').mkdir(parents=True,exist_ok=True)
data=Path('evidence/followup/inputs/full-return-outer-write.nl').read_text()
prefix,route=data.split('fn run(',1)
armed='fn run('+route
start=armed.index('            let Ticket { region, memory, target } = ticket;')
stop=armed.index('            let previous = replace(dest, u8(71));')
changes={
    'leak-actual-owner-at-full-return': (armed[:start]+armed[stop:]).replace('return observed@key;', 'return mark;'),
    'leak-actual-domain-at-full-return': armed.replace('            finalize_domain(region);\n','',1),
}
plans={}
for case, text in changes.items():
    (area/'inputs'/(case+'.nl')).write_text(prefix+text)
    plans[case]={'check':{'base':3,'head':3},'origin':'Track F: change limited to the tested run() branch',
                 'first':{'head':'P5-SCOPE-OBLIGATION'}}
(area/'oracle.json').write_text(json.dumps(plans,indent=2)+'\n')
