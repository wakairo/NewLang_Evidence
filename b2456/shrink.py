import sys,copy,os,subprocess,re,tempfile; sys.path.insert(0,'/tmp/s'); import fuzz56 as f
NL='/tmp/b2456p/newlangc'
def ver(p,d):
    open('/tmp/s/sh.nl','w').write(f.emit(p,d,{})); q=subprocess.run([NL,'/tmp/s/sh.nl'],capture_output=True,text=True,env=dict(os.environ,NL_PROTO_REPR='u')); m=re.search(r'\)\[([^\]]+)\]',q.stderr); return 'ACCEPT' if q.returncode==0 or m and m[1].startswith('V1') else m[1]
def cand(b):
    for i,s in enumerate(b):
        yield b[:i]+b[i+1:]
        if s[0]=='if':
            for a in cand(s[2]): yield b[:i]+[(s[0],s[1],a,s[3])]+b[i+1:]
            for a in cand(s[3]): yield b[:i]+[(s[0],s[1],s[2],a)]+b[i+1:]
        if s[0]=='alloc':
            for a in cand(s[2]): yield b[:i]+[(s[0],s[1],a)]+b[i+1:]
def shrink(seed,want,kinds):
    p,d=f.make(seed)
    def ok(p):
        try: return f.oracle(p,d)==kinds and ver(p,d)==want
        except KeyError: return False
    assert ok(p); go=True
    while go:
        go=False
        for c in cand(p):
            if ok(c): p=c; go=True; break
    ver(p,d); return p,d
