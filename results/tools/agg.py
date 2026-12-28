import json,sys,statistics as st
R=json.load(open(sys.argv[1]+'/results.json'));X=json.load(open('/home/user/r21/expected.json'))
def line(t,L):
    s=[r['check']['s'] for r in L];m=[max(r['check']['mb'],r.get('emit',{}).get('mb') or 0) for r in L]
    ok=sum(a<=10 and b<=1024 for a,b in zip(s,m));print(t,len(L),'wait-free',ok,'time med/max',round(st.median(s),2),max(s),'mem med/max',round(st.median(m)),round(max(m)))
A=[r for r in R.values() if r['check']['rc']==0];J=[r for r in R.values() if r['check']['rc']==3]
print(len(R),'other rc',[ (n,r['check']['rc']) for n,r in R.items() if r['check']['rc'] not in(0,3)])
line('accepted',A);line('rejected',J);line('rejected bad only',[r for n,r in R.items() if n[0]=='B' and r['check']['rc']==3])
print('good pass',sum(R[n]['pass'] for n in R if n[0]=='G'),'changed pass',sum(R[n]['pass'] for n in R if n[0]=='V'),'both',sum(R[n]['pass'] and R['G'+n[1:]]['pass'] for n in R if n[0]=='V'))
