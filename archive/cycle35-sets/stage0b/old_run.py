import subprocess,re,sys
d='/tmp/t35/oldcases/';N=sys.argv[1]
def r(*a):
    p=subprocess.run(a,capture_output=True,text=True);c=re.findall(r'\[([A-Z0-9][A-Z0-9-]+)\]',p.stderr);return p.returncode,(c or ['-'])[0]
for l in open(d+'list.tsv'):
    c,n,k=l.rstrip('\n').split('\t');f=d+f'{c}.{n}'
    a=r(N,'--check',f+'.nl');e=r(N,'--emit-c17-to','/tmp/t35/oc.c',f+'.nl');o=r(N,'--check',f+'.old')
    print(c,n,k[:32],'new',*a,'C',*e,'| old form',*o,sep='\t')
