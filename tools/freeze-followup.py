import json
from pathlib import Path
import re

original=Path('evidence/groups')
follow=Path('evidence/followup')
(follow/'inputs').mkdir(parents=True,exist_ok=True)
original_oracle=json.loads((original/'oracle.json').read_text())
cases=['full-return-outer-write','empty-return-outer-write',
       'nested-return-in-normally-continuing-arm','outer-owned-storage-live-read-loan',
       'leak-on-early-full-return','leak-domain-on-early-full-return','leak-on-inner-return']
new={}
for case in cases:
    source=(original/'inputs'/(case+'.nl')).read_text()
    source=re.sub(r'    assert\(\(([^\n]*?)\) \|\|\n\s*\(([^\n]*?)\)\);',
                  r'    let arm_one = \1;\n    let arm_two = \2;\n    assert(arm_one || arm_two);',source)
    if '\nfn allocate_flag()' in source:
        start=source.index('fn finish(')
        stop=source.index('fn allocate_flag()')
        source=source[:start]+source[stop:]
    source=re.sub(r'(!early && )([^;]+);',r'if (early) { false } else { \2 };',source)
    assert source!=(original/'inputs'/(case+'.nl')).read_text()
    (follow/'inputs'/(case+'.nl')).write_text(source)
    new[case]=original_oracle[case]
(follow/'oracle.json').write_text(json.dumps(new,indent=2)+'\n')
