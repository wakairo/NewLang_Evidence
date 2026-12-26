import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
Z=[open(f).read() for f in subprocess.run(['git','-C','/home/user/p2476','ls-files','*.nl'],capture_output=True,text=True).stdout.split() for f in ['/home/user/p2476/'+f]]
Z+=[json.loads(l)['source'] for l in open('/tmp/m/top.jsonl').readlines()[60::4]]
for f in ('exitmut','loopfuzz'): Z+=[json.loads(l)['source'] for l in open(f'/tmp/m/sets2-{f}.jsonl').readlines()[::8]]
def go(t):
    try: p=subprocess.run(['/tmp/ba/newlangc','--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=120)
    except subprocess.TimeoutExpired: return 'timeout'
    return 'ASAN' if 'Sanitizer' in p.stderr else p.returncode
import collections
with ThreadPoolExecutor(4) as x: print(len(Z),collections.Counter(x.map(go,Z)))
