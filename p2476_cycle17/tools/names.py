import json
exec(open('/tmp/plan.py').read().split("F=collections")[0])
import subprocess
now={t['name'] for t in json.loads(subprocess.run(['ctest','--show-only=json-v1'],cwd='/tmp/tr/b',capture_output=True,text=True).stdout)['tests']}
old={t['name'] for t in J['tests']}
D=set(open('/tmp/dele.txt').read().split())
gone=old-now-D
print('now',len(now),'gone beyond 285:',len(gone)); print(sorted(gone))
print('new',sorted(now-old))
import re
t=[n for n in sorted(now&old) if cls(n) in('fix','keepcheck')]
open('/tmp/run1.txt','w').write('\n'.join(t)); print(len(t))
from collections import Counter
print(Counter(cls(n) for n in now&old), Counter(cls(n) for n in gone))
