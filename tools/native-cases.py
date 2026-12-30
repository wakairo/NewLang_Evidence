from pathlib import Path
import json
import sys

folder=Path(sys.argv[1])
extra=folder/'runtime-cases'
(extra/'inputs').mkdir(parents=True,exist_ok=True)
cases={}
for name,first_kept in {
    'same-owner-true':True,'same-owner-false':True,
    'N2-typed-true':True,'N2-typed-false':False,
    'owner-entry-mixed-true':True,'owner-entry-mixed-false':False,
}.items():
    path=name+'.nl'
    (extra/'inputs'/path).write_bytes((folder/'inputs'/path).read_bytes())
    first='F2 F1' if first_kept else 'F1 F2'
    cases[name]={'check':{'base':0,'head':0},'origin':'fixed source projection',
                 'trace':[f'A1:24 A2:24 {first}','N1:24','A1:24 N2:24 F1']}
(extra/'oracle.json').write_text(json.dumps(cases,indent=2)+'\n')
