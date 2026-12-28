"""record.py の表（必ず入る効果）と、--audit-summaries の要約を比べる。 python3 table.py newlangc"""
import sys,re,json,subprocess,tempfile,collections
k=sys.argv.pop(1); sys.argv.append('true') ; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import record
def want(x):
    for t in x.split():
        m=re.fullmatch(r'(Change|Reset|入替え)\((\*?)(\w+)(.*)\)',t); yield m[1],m[3],m[4].lstrip('.')
def norm(p): return re.sub(r'\.','',p) if p=='.' else p
c=collections.Counter()
for n,t,x,_ in record.J:
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h: h.write(t); h.flush(); q=subprocess.run([k,'--audit-summaries',h.name],capture_output=True,text=True)
    S={z['function']:z for z in map(json.loads,q.stdout.splitlines()) if 'collected' in z}; s=S.get('h')
    if not s: c['要約なし：断る']+=1; continue
    if s['unused']: c['要約なし：'+s['unused']]+=1; continue
    for kind,p,w in want(x):
        w=re.sub(r'\[(\*|\d+)\]','[]',w).replace('.A','?').replace('A','?') if kind!='x' else w
        ok=False
        for e in s['effects']:
            pl='' if e['place']=='.' else e['place']
            if e['parameter']==p and (pl==w or not pl or w.startswith(pl+'.') or w.startswith(pl+'[') or w.startswith(pl+'?')) and (kind!='入替え' or e['kind']=='Exchange'): ok=True
        c['入っている' if ok else '漏れ']+=1
        if not ok: print('漏れ',n,x,s['effects'])
print(dict(c))
