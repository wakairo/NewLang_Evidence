"""places.py NEW DIR|LIST...: in an accepted program, every call that the source writes must have a `call` or an `inside` line of the audit at its own line and column (stage 2). Prints how many do not."""
import sys,json,subprocess,pathlib,collections
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import calls as K
from concurrent.futures import ThreadPoolExecutor
N=sys.argv[1]
def one(f):
    try: S=K.sites(pathlib.Path(f).read_text(errors='replace'))
    except Exception as e: return ('X',0,[])
    if not S or subprocess.run([N,'--check',f],capture_output=True).returncode: return ('-',0,[])
    J=[json.loads(x) for x in subprocess.run([N,'--audit-summaries',f],capture_output=True,text=True).stdout.split('\n') if x[:1]=='{']
    P={l.get('place') for l in J if 'call' in l or 'inside' in l}
    return ('ok',len(S),[(f,s) for s in S.items() if s[0] not in P])
for a in sys.argv[2:]:
    F=[x for x in open(a).read().split('\n') if x] if a.endswith('.txt') else sorted(map(str,pathlib.Path(a).rglob('*.nl')))
    R=[*ThreadPoolExecutor(3).map(one,F)];m=[y for r in R for y in r[2]]
    print(a,collections.Counter(r[0] for r in R),'sites',sum(r[1] for r in R),'without a line',len(m),collections.Counter(len(r[2]) for r in R if r[2]).most_common(3));[print('  ',*y) for y in m[:5]]
