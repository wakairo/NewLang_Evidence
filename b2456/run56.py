import subprocess,glob,os,re
def r(b,f,**k):
    q=subprocess.run([b,f],capture_output=True,text=True,env=dict(os.environ,**k)); m=re.search(r':(\d+):(\d+)-.*?error\((\w+)\)\[([^\]]+)\]',q.stderr) or re.search(r'()()error\((\w+)\)\[([^\]]+)\]',q.stderr)
    return 'C17 out' if q.returncode==0 else f'{m[4]} ({m[3]}) @{m[1]}' if m else f'? {q.returncode} {q.stderr[:80]}'
P=dict(NL_PROTO_REPR='u'); M='/tmp/b2456/newlangc'; N='/tmp/b2456p/newlangc'; X='/tmp/b2432b/newlangc'
o=['input\tmain edda6c4\tprototype\tnaive mutant']
for f in sorted(glob.glob('/tmp/s/in/*.nl')): o.append('\t'.join([os.path.basename(f)[:-3],r(M,f),r(N,f,**P),r(N,f,NL_PROTO_NAIVE='1',**P)]))
open('/tmp/s/status.tsv','w').write('\n'.join(o)+'\n'); print('\n'.join(x.replace('AVS-DECL-PROFILE (unsupported) @1','DECL') for x in o))
