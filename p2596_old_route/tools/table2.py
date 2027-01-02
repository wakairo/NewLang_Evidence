import json,re,collections as C,subprocess
n={l.split(': ',1)[1].strip() for l in subprocess.run(['ctest','-N'],cwd='/tmp/b/cfg-none',capture_output=True,text=True).stdout.splitlines() if re.match(r'\s+Test\s+#',l)}
R=[r for r in json.load(open('R.json')) if r[0] not in n]; c=json.load(open('coll.json')); k=json.load(open('kname.json'))
rows={l.split('\t')[0]:l.rstrip('\n').split('\t') for l in open('/tmp/w/o1/tests/p2596/kept.tsv')}
fam=C.defaultdict(list)
for x in rows:
    m=re.match(r'generated/([a-z_0-9]+)/|([a-z]*\d+)(?=[/-])|([a-z_-]+?)-\d+$',x); 
    if m: fam[next(g for g in m.groups() if g)].append(x)
by=C.defaultdict(list)
for s,v in c.items():
    for t in v['tests']: by[t].append(s)
hand={'p752_placements.unit':'AVS-UNIT-PROFILE ほか: p752の24行'}
out=[];bad=[];K=C.Counter()
for name,tg,cmd in R:
    S=by.get(name,[]); kept=[k[s] for s in S if s in k and k[s] in rows]; live=sorted({t for s in S if s not in k for t in c[s]['tests'] if t in n})
    for a in cmd:
        m=re.search(r'/tests/(.*\.nl)$',a)
        if m and m[1] in rows and m[1] not in kept: kept.append(m[1])
    f=re.match(r'p\d+',name)
    if not kept and not live and f: kept=sorted(fam[f[0]])
    oom=[x for x in kept if 'oom' in rows[x]]
    if re.search(r'oom|rollback|fail|alloc.*fail|resource|faults',name) and 'wrong-allocation' not in name and 'foreign' not in name and 'selected_oom' not in name or name.endswith('alloc.unit'): kind='確保の失敗'; sub=oom or [x for x in sorted(fam.get(f[0] if f else '',[])) if 'oom' in rows[x]]
    elif re.search('authen|seal|custody|identity|evidence|receipt|staging|owned|probe|lineage|challenge|roles|census|attack|metadata|proof',name): kind='記録の改変と持ち主'; sub=kept
    elif any(rows[x][1]!='0' for x in kept) and re.search('neg|refus|wrong|reject|boundary',name): kind='断る理由'; sub=kept
    else: kind='値とC'; sub=kept
    extra=['p2186_entry_evidence.integration'] if kind=='記録の改変と持ち主' else []
    if kind=='確保の失敗': extra=['p694_named_output.integration','p2596_ordinary.integration']
    if not sub and not live: bad.append((name,kind,[x.split('/')[-1] for x in cmd][-4:]))
    K[kind]+=1
    out.append((name,kind,len(sub),' '.join(sub[:400]),' '.join(extra+live)))
with open('ev/removed_tests.tsv','w') as o:
    o.write('消した試験\t見ていた事\t行の数\tp2596_kept の行\tほかに同じ事を見る試験\n')
    for x in sorted(out): o.write('\t'.join(map(str,x))+'\n')
print(len(out),K,len(bad)); [print(b) for b in bad]
