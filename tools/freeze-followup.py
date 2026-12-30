import json
from pathlib import Path

def read(group):
    return json.loads(Path('evidence/groups',group,'oracle.json').read_text())

def follow(group, additions, oracle):
    out=Path('evidence/followup')/group
    (out/'inputs').mkdir(parents=True,exist_ok=True)
    for case, path in additions.items():
        (out/'inputs'/(case+'.nl')).write_bytes(Path('probes',path+'.nl').read_bytes())
    (out/'oracle.json').write_text(json.dumps(oracle,indent=2)+'\n')

plan=read('formal')['runtime-actual-and-terminal-result']
for group in ('formal','integrated'):
    follow(group,{'runtime-actual-corrected':'formal-correct'},{'runtime-actual-corrected':plan})
trace={'0':'A1:1 F1 A2:1 A3:1 F3 F2','1':'N1:1 A2:1 A3:1 F3 F2',
       '2':'A1:1 F1 N2:1 A3:1 F3','3':'A1:1 F1 A2:1 N3:1 F2','1,2':'N1:1 N2:1 A3:1 F3',
       '1,3':'N1:1 A2:1 N3:1 F2','2,3':'A1:1 F1 N2:1 N3:1','1,2,3':'N1:1 N2:1 N3:1'}
positives={
    'loop-same-owner-break-return':'continue then loop Return on true, break then tail on false',
    'loop-same-owner-explicit-early':'ordinary early Return guard plus continue/Return/break/tail',
}
negatives={
    'loop-same-owner-drop':'P5-SCOPE-OBLIGATION',
    'loop-same-owner-ended':'P3-USE-AFTER-CONSUME',
    'loop-same-owner-replace':'P14-LOOP-PRECISION',
}
names={name:name for name in (*positives,*negatives)}
controls={name:{'check':{'base':0,'head':0},'origin':'Track F additional '+path,'trace':trace}
          for name,path in positives.items()}
controls.update({name:{'check':{'base':3,'head':3},'origin':'Track F additional',
                       'first':{'base':code,'head':code}} for name,code in negatives.items()})
follow('loop',names,controls)
integrated=Path('evidence/followup/integrated')
case='loop-same-owner-break-return'
(integrated/'inputs'/(case+'.nl')).write_bytes(Path('probes',case+'.nl').read_bytes())
extra=json.loads((integrated/'oracle.json').read_text())
extra[case]={**controls[case],'check':{'base':3,'head':0}}
(integrated/'oracle.json').write_text(json.dumps(extra,indent=2)+'\n')
