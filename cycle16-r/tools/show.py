"""show.py OUT [ORIG] : results.json の短いまとめ"""
import json,sys,collections,re
r=json.load(open(sys.argv[1]+'/results.json')); e=json.load(open((sys.argv[2] if len(sys.argv)>2 else 'orig')+'/expected_bad.json'))
c=collections.defaultdict(collections.Counter)
for k,v in r['good'].items(): c[k.split('/')[1]][v['verdict']]+=1
for k,v in c.items(): print(k,dict(v))
print(r['time_summary'])
for k,v in r['good'].items():
    if v['verdict']=='rejected': print('REJ',k[5:-4],v['check']['diag'].split('\n')[0].split(k)[-1][1:150])
    elif v['verdict']!='pass': print(v['verdict'],k[5:-4],[(a,b[s]) for a,b in v.items() if isinstance(b,dict) for s in b if isinstance(b[s],dict) and (b[s].get('rc') or b[s].get('ok') is False)][:1] or v['emit_lib']['diag'][:200])
def loc(x):
    m=re.search(r'pnk:(\d+):.*?\[([\w-]+)\]',x['diag']); return (int(m[1]),m[2]) if m else (0,x['diag'][:80])
def judge(k,v,which='bad'):
    """見分けた=悪い操作の行(漏れは残ったまま出る出口・合流も可)で止まり、1か所直した対照が同じ所で同じ理由では止まらない"""
    if v[which]['rc']==0: return '誤受理'
    a=loc(v[which]); t=loc(v['bad_twin']) if v['bad_twin']['rc'] else None
    if not a[0] or v[which]['rc'] not in (1,2,3): return '証拠なし'
    return '見分けた' if a[0] in e[k]['accept_lines'] and a!=t else '別の所で停止'
if __name__=='__main__':
    print('bad',dict(collections.Counter(judge(k,v) for k,v in r['bad'].items())),'emptymain',dict(collections.Counter(judge(k,v,'bad_emptymain') for k,v in r['bad'].items())))
    for k,v in r['bad'].items():
        j=judge(k,v); t=v['bad_twin']
        if j!='見分けた' or t['rc'] or judge(k,v,'bad_emptymain')!=j: print(k,j,'want',e[k]['accept_lines'],'got',loc(v['bad']) if v['bad']['rc'] else 'ACCEPT','empty',judge(k,v,'bad_emptymain'),'twin',loc(t) if t['rc'] else 'ACCEPT')
