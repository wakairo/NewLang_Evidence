import json,sys
i=int(sys.argv[1])
x=next(x for x in json.load(open('/tmp/h2/faults.json')) if x['id']==i)
p='/tmp/w/tree/src/'+x['file']; L=open(p).read().split('\n')
n={12:891,31:2237,32:160,38:3044,43:3473}[i]-1
assert L[n]==x['old'],L[n]
L[n]=x['new']; open(p,'w').write('\n'.join(L)); print('mutated',x['file'],n+1,x['new'].strip())
