"""候補が出した直しの文（fix: と likely fix:）を、断った番号ごとに数える。出すのは番号と数だけ。python3 fixes.py COMPILER..."""
import json,sys,re,subprocess,tempfile,pathlib,collections
K=collections.Counter
def out(c,src):
    with tempfile.TemporaryDirectory() as x:
        (pathlib.Path(x)/'port.nl').write_text(src)
        p=subprocess.run([c,'--errors=some','--emit-c-library','port','port.nl'],cwd=x,stdout=subprocess.PIPE,stderr=subprocess.STDOUT); return p.stdout.decode()
R=json.load(open('/mnt/project-files/v2585/corpus-do-not-open.json'))
for c in sys.argv[1:]:
    T={'A':collections.defaultdict(K),'他':collections.defaultdict(K)}; kinds=K()
    for r in R:
        g='A' if r['name'].startswith('A') else '他'
        for s in r['snaps']:
            if s['ok']: continue
            code=None
            for l in out(c,s['src']).splitlines():
                m=re.search(r'error\(\w+\)\[([\w-]+)\]',l)
                if m: code=m[1]; T[g][code]['診断']+=1; continue
                m=re.match(r'\s*note: ([a-z ,]*?fix)\b[^:]*:',l)
                if m and code: T[g][code][m[1]]+=1
                m=re.match(r'\s*note: ([a-zA-Z ,-]{1,40}?):',l)
                kinds[m[1] if m else 'note-other' if 'note:' in l else '-']+=1
    print('=====',c,dict(kinds))
    for k in sorted(set(T['A'])|set(T['他']),key=lambda k:-(T['A'][k]['診断']+T['他'][k]['診断'])): print(k,dict(T['A'][k]),dict(T['他'][k]))
