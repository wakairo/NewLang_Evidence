import json as J
def fmt(v,w,d=0):
    nl=lambda k: '\n'+' '*(w*k) if w else ''
    if isinstance(v,list): return '[]' if not v else '['+','.join(nl(d+1)+fmt(x,w,d+1) for x in v)+nl(d)+']'
    if isinstance(v,dict): return '{}' if not v else '{'+','.join(nl(d+1)+J.dumps(k)+(': ' if w else ':')+fmt(x,w,d+1) for k,x in v.items())+nl(d)+'}'
    return v.s if isinstance(v,Raw) else J.dumps(v)
class Raw:
    def __init__(s,t): s.s=t
def deep(v): return 1+max([0]+[deep(x) for x in (v.values() if isinstance(v,dict) else v)]) if isinstance(v,(list,dict)) else 0
def cases(r):
    def gen(d):
        k=r.random()
        if d and k<.3: return [gen(d-1) for _ in range(r.randint(0,3))]
        if d and k<.6: return {r.choice(['a','"q"','\u3042','','x y'])+str(i):gen(d-1) for i in range(r.randint(0,3))}
        return r.choice([True,False,None,'s\n\\','']+[Raw(x) for x in('0','-1','12.50','1e5','0.0E-3','-0.1e+9')])
    def show(v):
        sp=lambda: r.choice(['','',' ','\n\t'])
        if isinstance(v,list): return '['+sp()+','.join(sp()+show(x)+sp() for x in v)+']'
        if isinstance(v,dict): return '{'+sp()+','.join(sp()+J.dumps(k)+sp()+':'+sp()+show(x)+sp() for k,x in v.items())+'}'
        return fmt(v,0)
    def call(t,w,room): return [('in','u8',list(t)),('out','u8',[0]*room),w,('ref','usize',0)]
    for _ in range(80):
        v=gen(r.choice([0,2,5])); w=r.choice([0,2,4]); o=list(fmt(v,w).encode()); t=(r.choice(['',' '])+show(v)+r.choice(['','\n'])).encode()
        yield 'json_format',call(t,w,len(o)+2),0,[o+[0,0],[len(o)]]
        if len(o)>1: yield 'json_format',call(t,w,len(o)-1),6,[o[:-1],[len(o)-1]]
        # a small damage: right or wrong as Python says (without its NaN and Infinity)
        b=bytearray(t); b[r.randrange(len(b))]=r.choice(b'[]{},:"\\0 1e.tn-\x01'); b=bytes(b)
        try:
            u=J.loads(b.decode(),parse_float=Raw,parse_int=Raw,parse_constant=lambda x:1/0,object_pairs_hook=lambda p:dict(p) if len(dict(p))==len(p) else 1/0); ok=True
        except ZeroDivisionError: continue
        except ValueError: ok=False
        if ok: 
            yield 'json_format',call(b,w,400),0,[None,None]
        else: yield 'json_format',call(b,w,400),('not',0),[None,None]
    for t,c,at in((b'',1,0),(b' ',1,1),(b'[1,]',2,3),(b'01',3,0),(b'1.',3,2),(b'-',3,1),(b'"a',1,2),(b'"\\x"',4,2),(b'"\\u12g4"',4,5),(b'1 2',7,2),(b'['*17,5,16),(b'{"a"}',2,4),(b'nul',1,3),(b'nulk',2,3),(b'{1:2}',2,1),(b'[1}',2,2),(b'\x00',2,0),(b'1e',3,2),(b'1e+',3,3),(b'"\\',1,2),(b'"\\u1',1,4),(b'{"a"',1,4),(b'{"a":',1,5),(b'[1',1,2),(b'{',1,1),(b'"\n"',4,1)):
        yield 'json_format',call(t,0,60),c,[None,[at]]
    yield 'json_format',call(b'['*16+b']'*16,0,60),0,[list(b'['*16+b']'*16)+[0]*28,[32]]
