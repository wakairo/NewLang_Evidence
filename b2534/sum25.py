import glob,json,sys
r=[]
for f in glob.glob('/tmp/w/t2525/*'):
    L=open(f).read().split('\n')
    try: d=json.loads(L[0])
    except Exception: continue
    s=sum(d['states']); r.append((d['total']/2.327e9,s,sum(d['again_states']),sum(d['limit']),d['joins'],sum(d['states'][4:]),sum(d['ticks'])/2.327e9,int(L[1])/1000))
r.sort(reverse=True);t=sum(x[0] for x in r);S=sum(x[1] for x in r)
print(len(r),'compiles; compiler s %.1f wall %.1f'%(t,sum(x[7] for x in r)),'search s %.1f'%sum(x[6] for x in r),'states %d again %.2f loop share %.2f top10 %.2f'%(S,sum(x[2] for x in r)/S,sum(x[5] for x in r)/S,sum(x[0] for x in r[:10])/t))
for x in r[:3]: print(['%.2f'%y for y in x])
