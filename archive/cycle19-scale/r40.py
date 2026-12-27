"""r40.py COMPILER R18DIR WORK [LASTWORK]: the 40 published originals of cycle 18 (Evidence 8465a196, unpacked in R18DIR) and their 40 bad ones.
Not an independent measurement any more. Clang's ASan is left out here (its runtime is not on this machine). A bad program is `at the fault`
when a diagnostic (--errors=some) that is not the recursion one is inside the function where BAD.md puts the fault
(B27 to B29 use a span after the exchange: the refusal of the exchange itself counts)."""
import sys,json,re,subprocess,pathlib,collections
comp,R,W=sys.argv[1],pathlib.Path(sys.argv[2]).resolve(),pathlib.Path(sys.argv[3]).resolve(); last=pathlib.Path(sys.argv[4]) if len(sys.argv)>4 else None
for k in('good','bad'): subprocess.run([sys.executable,'-I',str(R/'measure/measure.py'),comp,str(R/k),str(W/k)],check=True,capture_output=True)
load=lambda w,k:{r['id']:r for r in json.load(open(w/k/'results.json'))}
g,b=load(W,'good'),load(W,'bad'); diag=lambda w,k,i:''.join(p.read_text() for p in(w/k/'w'/f'{i}.diag',w/k/'w'/f'{i}.all.diag') if p.exists())
ok=lambda r:r['check']==0 and r.get('emit')==0 and all(v=='ok' for n,v in r['runs'].items() if n!='clang/san'); codes=lambda t:re.findall(r':(\d+):\d+-\d+:\d+: error\(\w+\)\[([A-Z0-9-]+)\]',t)
A=[i for i in g if ok(g[i])]; print(f'good: {len(A)}/40 pass, large {sum(i[0]=="L" for i in A)}/6; accepted but not right: {[(i,g[i]["runs"]) for i in g if g[i]["check"]==0 and not ok(g[i])]}')
for i in g:
    if g[i]['check']: print('  refused',i,list(dict.fromkeys(f'{c}:{l}' for l,c in codes(diag(W,'good',i))))[:6],f"{g[i]['check_s']} s")
rows={m[1]:int(m[2]) for l in open(R/'BAD.md') if (m:=re.match(r'\| (B\d+) \|.*?\| (\d+) \| [^|]*\|\s*$',l))}; hit=[]
for i in b:
    t=(R/'bad'/f'{i}.pank').read_text().splitlines(); n=rows[i]; s=max(j for j in range(n) if re.match(r'(export\(c\) )?fn ',t[j]))+1; e=next(j for j in range(n-1,len(t)) if t[j].startswith('}'))+1
    if any(s<=int(l)<=e and c!='P11-RECURSIVE-ANALYSIS-PRECISION' or c=='HEAP-ARRAY-IN-USE' and i in('B27','B28','B29') for l,c in codes(diag(W,'bad',i))): hit.append(i)
print(f'bad: {sum(r["check"]==3 for r in b.values())}/40 refused, FALSE ACCEPTANCES {[i for i in b if b[i]["check"]==0]}, at the fault {len(hit)}/40, not: {[(i,rows[i],codes(diag(W,"bad",i))[:4]) for i in b if i not in hit]}')
for i in('B15','B25'): print(' ',i,'line',rows[i],codes(diag(W,'bad',i))[:5])
if last: 
    for k,n in(('good',g),('bad',b)):
        o=load(last,k); print(k,'changed since the last:',[(i,o[i]['check'],n[i]['check']) for i in n if o[i]['check']!=n[i]['check']])
