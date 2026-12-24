import subprocess,sys,re
comp,f,code=sys.argv[1:4]
src=open(f).read()
def bad(s):
    open('/tmp/s.nl','w').write(s)
    p=subprocess.run([comp,'--check','/tmp/s.nl'],capture_output=True); return code.encode() in p.stderr
assert bad(src)
toks=re.split(r'(?<=[;}\n])|(?<=, )',src)
n=len(toks)//2
while n:
    i=0; ch=False
    while i<len(toks):
        t=toks[:i]+toks[i+n:]
        if bad(''.join(t)): toks=t; ch=True
        else: i+=n
    if not ch or n>1: n//=2
print(''.join(toks))
