import json as J
def no(x): raise ValueError
def good(t):
    try: J.loads(t,parse_constant=no); return True
    except ValueError: return False
def make(r,d):
    q=r.randrange(9 if d else 6)
    if q<6: return ['1','-0.5e+3','"a\\u00e9\\n"','true','null',' false '][q]
    if q==6: return '['+', '.join(make(r,d-1) for _ in range(r.randrange(4)))+' ]'
    return '{ '+','.join('"k%d" : '%i+make(r,d-1) for i in range(r.randrange(4)))+'}'
def cases(r):
    for k in range(200):
        t=make(r,4)
        if r.random()<.5:
            i=r.randrange(len(t)); t=t[:i]+r.choice(['','x','"',',','0','\\','\n','}'])+t[i+r.randrange(2):]
        yield 'json_ok',[('in','u8',list(t.encode()))],good(t),[]
