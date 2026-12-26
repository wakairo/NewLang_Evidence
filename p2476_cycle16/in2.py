import json,re,collections,os,subprocess,sys
sys.argv=['x']
src=open('intest.py').read().split("who=")[0];exec(src)
X=json.load(open('intest.json'));K=collections.Counter();D=[]
for x in X:
    if x[2][0]==0 and x[3][0]==0:continue
    p='/home/user/w/inl16/'+x[0]+'.nl';t=open(p,errors='replace').read()
    if 'LiveTail' not in t: print('noLT',x[:4]);continue
    r=rewrite(t)
    if not r: print('norewrite',x[:4]);continue
    q='rw/in_'+x[0]+'.nl';open(q,'w').write(r);w=run(q,'30')
    D.append((x[0],x[1],x[2][:2],w[:2]));K[(x[2][0],x[2][1],w[0],w[1])]+=1
json.dump(D,open('in2.json','w'))
for k,v in sorted(K.items()):print(v,*k)
