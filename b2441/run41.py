import subprocess,glob,os,re
def r(b,f,**k):
    q=subprocess.run([b,f],capture_output=True,text=True,env=dict(os.environ,**k)); m=re.search(r':(\d+):(\d+)-.*?error\((\w+)\)\[([^\]]+)\]',q.stderr) or re.search(r'()()error\((\w+)\)\[([^\]]+)\]',q.stderr)
    return 'C17 out' if q.returncode==0 else f'{q.returncode} {m[4]} ({m[3]}) @{m[1]}'
P=dict(NL_PROTO_REPR='u',NL_PROTO_MANY='1',NL_PROTO_LOOP='1')
o=['input\tmain 151ddf8\tprototype']
for f in sorted(glob.glob('in/*.nl')): o.append('\t'.join([f[3:-3],r('/tmp/m0/newlangc',f),r('/tmp/m1/newlangc',f,**P)]))
open('status.tsv','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
