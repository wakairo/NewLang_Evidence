import json,statistics as st
A,B,C=[[json.loads(l) for l in open(f'/tmp/w/all{m}.jsonl')] for m in (1,2,3)]
base={}
for l in open('/tmp/w/base.tsv'):
    f=l.rstrip('\n').split('\t'); base.setdefault((f[0].split('/')[0],f[1]),set()).add((f[2]=='0',f[3]))
print(len(A),'differ from plain compiler:',sum((d['ok'],d['code']) not in base[(d['set'],d['id'].split('#')[0])] for d in A),' memo changes text:',sum(a['err']!=c['err'] or a['ok']!=c['ok'] for a,c in zip(A,C)),'answers differ for same input',sum(b['differ'] for b in B))
f=sum(d['total'] for d in A)/sum(d['t'] for d in A); print('ticks/s',f/1e9); f=2.1e9 if f<1 else f
def parts(d):
    t=d['ticks']; return dict(join=t[0]+t[4],ask=t[1]+t[2]+t[5]+t[6],contra=t[3]+t[7],inq=d['inquiry_ticks']-sum(t),seal=d['seal_ticks'],clone=d['clone_ticks'],loop=sum(t[4:]))
def pct(v,p): v=sorted(v); return v[min(len(v)-1,int(len(v)*p))]
print('\nall: seconds by part')
for ok in (True,False):
    X=[d for d in A if d['ok']==ok]; T=sum(d['total'] for d in X)
    P={k:sum(parts(d)[k] for d in X)/T for k in parts(X[0])}
    print('ok' if ok else 'ref',len(X),'sum %.0fs med %.3f p95 %.3f p99 %.3f max %.2f'%(T/f,*[pct([d['total']/f for d in X],p) for p in (.5,.95,.99)],max(d['total'] for d in X)/f),{k:round(v,3) for k,v in P.items()},'other',round(1-P['join']-P['ask']-P['contra']-P['inq']-P['seal']-P['clone'],3))
print('\nby size of source')
for lo,hi in ((0,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000),(16000,99999)):
    for ok in (True,False):
        I=[i for i,d in enumerate(A) if d['ok']==ok and lo<=d['size']<hi]
        if len(I)<5: continue
        v=[A[i]['total']/f for i in I]
        def g(fn,S=A): v=[fn(S[i]) for i in I]; return '/'.join(f'{x:.0f}' for x in (pct(v,.5),pct(v,.95),pct(v,.99)))
        print(lo,hi,'ok ' if ok else 'ref',len(I),'t %.3f/%.3f/%.3f max %.2f'%(pct(v,.5),pct(v,.95),pct(v,.99),max(v)),'states',g(lambda d:sum(d['states'])),'again%%',round(100*sum(sum(B[i]['again_states']) for i in I)/max(1,sum(sum(B[i]['states']) for i in I))),'questions',g(lambda d:d['questions']),'cloneKB',g(lambda d:d['clone_bytes']/1e3),'sealKB',g(lambda d:(d['seal_bytes']+d['compare_bytes'])/1e3))
S=sum(sum(b['states']) for b in B); print('\nstates',S,'failed',sum(sum(b['failed_states']) for b in B)/S,'again',sum(sum(b['again_states']) for b in B)/S,'searches',sum(sum(b['searches']) for b in B),'limit',sum(sum(b['limit']) for b in B),'programs at limit',sum(sum(b['limit'])>0 for b in B))
print('states loop',sum(sum(b['states'][4:]) for b in B)/S,'join',sum(b['states'][0]+b['states'][4] for b in B)/S)
print('\nslowest by main cause (over 1 s)')
import collections
c=collections.Counter(); ct=collections.Counter()
for d in A:
    if d['total']/f>1:
        p=parts(d); k={'join+ask+contra':p['join']+p['ask']+p['contra'],'inq-rest':p['inq'],'seal':p['seal'],'clone':p['clone']}; n=max(k,key=k.get); L='search loop' if n[0]=='j' and p['loop']>k[n]/2 else 'search join' if n[0]=='j' and p['join']>k[n]/2 else n
        c[d['set'],d['ok'],L]+=1
for k,v in c.items(): print(k,v)
print('\nmemo what-if')
for ok in (True,False):
    X=[(a,c) for a,c in zip(A,C) if a['ok']==ok]
    print(ok,'%.0f -> %.0f s'%(sum(a['total'] for a,_ in X)/f,sum(c['total'] for _,c in X)/f),'max %.2f -> %.2f'%(max(a['total'] for a,_ in X)/f,max(c['total'] for _,c in X)/f),'p99 %.3f -> %.3f'%(pct([a['total']/f for a,_ in X],.99),pct([c['total']/f for _,c in X],.99)))
for a,c in sorted(zip(A,C),key=lambda x:-x[0]['total'])[:22]: print(a['set'],a['id'],a['ok'],'%.2f -> %.2f'%(a['total']/f,c['total']/f),{k:round(v/a['total'],2) for k,v in parts(a).items()})
