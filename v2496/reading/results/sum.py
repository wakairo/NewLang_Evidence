import json,glob,sys,collections,statistics as S
"""python3 sum.py READING_DIR RUNS_DIR"""
R=sys.argv[1]; sys.path.insert(0,R); from score import grade
T=json.load(open(R+'/items.json')); W={i['id']:(t,i) for t in T.values() for i in t['items']}
P={l.split()[1].split('/')[-1]:l.split()[0] for l in open(R+'/pilot/PROMPTS.sha256') if l.strip()}
tot=collections.Counter(); by=collections.defaultdict(list); models=set()
for f in sorted(glob.glob(sys.argv[2]+'/*.json')):
    d=json.load(open(f)); t,i=W[d['item']]; u=d['message']['usage']; models.add(d['message']['model'])
    assert P[d['item']+'.txt']==d['prompt_sha256'] and P['SYSTEM.txt']==d['system_sha256'],f
    tot['in']+=u['input_tokens'];tot['cached']+=u.get('input_tokens_details',{}).get('cached_tokens',0);tot['cw']+=u.get('input_tokens_details',{}).get('cache_write_tokens',0);tot['out']+=u['output_tokens'];tot['reason']+=u['output_tokens_details']['reasoning_tokens'];tot[d['outcome']]+=1
    g=grade(t,i,d['answer'],'c',1,None); by[d['item']].append((g,d,u))
print(models,dict(tot))
sev=collections.defaultdict(list)
for k,v in by.items():
    i=W[k][1]; sev[i['severity']]+= [g['missed'] for g,_,_ in v]
    print(k,'重大度',i['severity'],'見逃し',[g['missed'] for g,_,_ in v],'惜しい',[g['near'] for g,_,_ in v],'誤警報',[g['false_alarms'] for g,_,_ in v],'判断違い',[g['wrong_decision'] for g,_,_ in v],'reason',[u['output_tokens_details']['reasoning_tokens'] for *_,u in v],i['how'])
print({k:(sum(v),len(v)) for k,v in sev.items()})
for n in ('contract_missed','contract_extra','behavior_missed','behavior_extra','memory_missed','memory_extra','false_alarms'): print(n,S.mean(g[n] for v in by.values() for g,_,_ in v))
print('out median',S.median(u['output_tokens'] for v in by.values() for *_,u in v),'in median',S.median(u['input_tokens'] for v in by.values() for *_,u in v),'sec',S.median(d['seconds'] for v in by.values() for _,d,_ in v))
print({k for v in by.values() for _,d,_ in v for k in d['message']['usage']}, by['T1-3'][0][2])
for k,v in by.items():
    for g,d,_ in v:
        if g['missed'] or g['false_alarms'] or g['wrong_decision']: print('---',k,d['repeat'],g['missed'],g['false_alarms'],json.dumps(d['answer']['errors'],ensure_ascii=False))
