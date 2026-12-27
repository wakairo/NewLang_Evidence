MIN,MAX=-2**63,2**63-1
class F(Exception): pass
def value(t):
    at=0; bad=False
    def fit(v):
        nonlocal bad
        if not MIN<=v<=MAX: bad=True; return 0
        return v
    def pk():
        return t[at] if at<len(t) else ''
    def sp():
        nonlocal at
        while pk()==' ': at+=1
    def fac():
        nonlocal at,bad
        sp()
        if pk()=='-': at+=1; return fit(-fac())
        if pk()=='(':
            at+=1; v=su(); sp()
            if pk()!=')': bad=True; return 0
            at+=1; return v
        if not pk().isdigit(): bad=True; return 0
        v=0
        while pk().isdigit():
            if v>10**17: bad=True; return 0
            v=v*10+int(pk()); at+=1
        return v
    def pr():
        nonlocal at,bad
        v=fac()
        while True:
            sp(); c=pk()
            if c=='' or c not in '*/': return v
            at+=1; w=fac()
            if c=='*':
                if max(abs(v),abs(w))>3000000000: bad=True; v=0
                else: v*=w
            elif w==0: bad=True; v=0
            else: v=fit(abs(v)//abs(w)*(1 if (v<0)==(w<0) else -1))
    def su():
        nonlocal at
        v=pr()
        while True:
            sp(); c=pk()
            if c=='' or c not in '+-': return v
            at+=1; w=pr(); v=fit(v+w) if c=='+' else fit(v+fit(-w))
    v=su(); sp()
    return None if bad or at<len(t) else v
def make(r,d):
    q=r.random()
    if d==0 or q<.25: return str(r.choice([0,1,7,12,300,99999999999]))
    if q<.35: return '-'+make(r,d-1)
    if q<.55: return '('+make(r,d-1)+')'
    return make(r,d-1)+r.choice([' + ','-','*',' / '])+make(r,d-1)
def cases(r):
    for k in range(150):
        t=make(r,4)
        if r.random()<.2: i=r.randrange(len(t)+1); t=t[:i]+r.choice('()+x ')+t[i:]
        v=value(t); yield 'evaluate',[('in','u8',list(t.encode())),('ref','i64',5)],v is not None,[[5 if v is None else v]]
