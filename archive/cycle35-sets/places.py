"""places.py NEW DIR|LIST...: in an accepted program, every call that the source writes must have a `call` or an `inside` line of the audit at its own line and column (stage 2). Prints how many do not, and apart from that whether the premises were matched there: held (a `call` line whose premises all hold), matched in the body (only `inside` lines, and nothing is left: what does not hold there by itself was carried to the premises of the caller), NOT MATCHED (a line, but the audit says that it could not tell or that a premise does not hold). `worst` of all lines of a place counts."""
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
    P={l.get('place') for l in J if 'call' in l or 'inside' in l}; c=collections.Counter(); e=[]; D=collections.defaultdict(list)
    for l in J:
        if l.get('place') and ('call' in l or 'inside' in l): D[l['place']].append(l)
    for q in S:
        g=[l for l in D[q] if 'call' in l]; a=[l for l in g if 'by_premises' in l]; i=[l for l in D[q] if 'inside' in l]
        if not D[q]: k='no line'
        elif a and len(a)==len(g): k='asked at the call: '+('all hold' if all(l['by_premises'] is None for l in a) else 'not held: '+str(next(l['by_premises'] for l in a if l['by_premises'])))
        elif i: w=[l['not_carried'] for l in i if l.get('not_carried')]; k='only in the body: '+('matched' if not w and all(l['passed'] for l in i) else 'NOT MATCHED '+str(w[:1]))
        else: k='a line, NOT MATCHED'
        c[k]+=1
        if 'call: ' not in k: e.append((k,f,q,S[q]))
    return ('ok',len(S),[(f,s) for s in S.items() if s[0] not in P],c,e)
for a in sys.argv[2:]:
    F=[x for x in open(a).read().split('\n') if x] if a.endswith('.txt') else sorted(map(str,pathlib.Path(a).rglob('*.nl')))
    R=[*ThreadPoolExecutor(3).map(one,F)];m=[y for r in R for y in r[2]]
    print(a,collections.Counter(r[0] for r in R),'sites',sum(r[1] for r in R),'without a line',len(m),collections.Counter(len(r[2]) for r in R if r[2]).most_common(3));[print('  ',*y) for y in m[:5]]; T=sum((r[3] for r in R if len(r)>3),collections.Counter()); [print(f'  {n:7} {k}') for k,n in T.most_common()]; [print('     ',*y) for y in [z for r in R if len(r)>3 for z in r[4]][:12]]
