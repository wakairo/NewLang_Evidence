import json,subprocess,os,collections,re
K=re.findall(r'\b(NL_CHECKED_\w+)',re.sub(r'/\*.*?\*/','',open('/tmp/p2432/include/newlang/checked.h').read().split('} NLCheckedKind')[0],flags=re.S))
C=collections.Counter(); ex={}
for x in json.load(open('/tmp/q/one.json')):
    if x[1]==0 and x[3]==4:
        q=subprocess.run(['/tmp/b1/newlangc',x[0]],capture_output=True,text=True,env=dict(os.environ,NL_PROTO_REPR='u',NL_PROTO_MANY='1',NL_PROTO_ALL='1'))
        l=[y for y in q.stderr.splitlines() if y.startswith('DBG')]
        k=' | '.join(re.sub(r'kind (\d+)',lambda m:K[int(m[1])],y[4:]) for y in l); C[k]+=1; ex.setdefault(k,x[0])
for k,v in C.most_common(): print(v,k,ex[k].split('tests/')[1])
