"""F の expected.tsv と、書き出した要約の効果を比べる。広い書き方は足りている。"""
import sys,json,subprocess,re,collections
nc,d=sys.argv[1:3]

def path(s): return re.findall(r'\w+|\?|\[\]',re.sub(r'\[[^\]]*\]','[]',s.replace('.A','?')))
bad=[];why=collections.Counter();wide=collections.Counter()
for l in open(d+'/expected.tsv'):
    n,name,must,no=l.rstrip('\n').split('\t')
    r=subprocess.run([nc,'--audit-summaries',f'{d}/{n}.nl'],capture_output=True,text=True)
    fs={j['function']:j for j in map(json.loads,r.stdout.splitlines()) if 'collected' in j}
    h=fs.get('h')
    if not h: why['定義を断った (%d)'%r.returncode]+=1; continue
    if h['unused']: why[h['unused']]+=1; continue
    why['比べた']+=1
    if not h['effects_known']: bad.append((name,'unknown')); continue
    for k,pl in re.findall(r'(\S+?)\(([^)]*)\)',must):
        par=re.match(r'\w+',pl).group(); want=path(pl[len(par):])
        if not any(e['parameter']==par and path(e['place'])==want[:len(path(e['place']))] and (k!='入替え' or e['kind']=='Exchange') for e in h['effects']): bad.append((name,k,pl,h['effects']))
    for k,pl in re.findall(r'(\S+?)\(([^)]*)\)',no):
        par=re.match(r'\w+',pl).group(); w=path(pl[len(par):])
        if any(e['parameter']==par and path(e['place'])==w[:len(path(e['place']))] and (k!='入替え' or e['kind']=='Exchange') for e in h['effects']): wide[name]+=1
print(dict(why)); print('漏れ',len(bad),bad[:20]); print('広過ぎ',dict(wide))
