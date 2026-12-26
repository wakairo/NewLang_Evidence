import json,sys,collections
r=json.load(open(sys.argv[1]+'/results.json')); full=len(sys.argv)>2
c=collections.Counter((k.split('/')[1],v['verdict']) for k,v in r['good'].items()); print(dict(c)); print(r['time_summary'])
for k,v in r['good'].items():
    if v['verdict']!='pass': print(v['verdict'],k[5:],'|',(v['check']['diag'] or json.dumps({a:b for a,b in v.items() if a!='check'},ensure_ascii=False))[:600 if full else 260])
print('--bad')
for k,v in r['bad'].items(): print(k,{x:(v[x]['rc'],v[x]['diag'][:200]) for x in v})
