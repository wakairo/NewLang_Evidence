"""premnest35.py の本の、None を渡す呼出しを、None の腕だけにした関数の呼出しに書き換える（意味は同じ）。来ない腕のせいの警報や断りなら消える。
usage: deadarm35.py newlangc 初め 本数 [premrec35]"""
import re,sys,collections
NO='Option<ptr<Node>>::None'
def close(s,i):  # s[i] は '{'
    d=0
    for j in range(i,len(s)):
        d+=(s[j]=='{')-(s[j]=='}')
        if d==0: return j
def none(body):
    while 'match m {' in body:
        i=body.index('match m {'); e=close(body,i+8); a=body.index('{',i+9); body=body[:i]+'{ '+body[a+1:close(body,a)]+'} '+body[e+1:]
    return re.sub(r', m, c,',f', {NO}, c,',body)
def calls(s): return re.sub(r'\b(f\d)\((\w+), (\w+), '+re.escape(NO)+r', ',lambda m:f'{m[1]}n({m[2]}, {m[3]}, {NO}, ',s)
def rewrite(t):
    o=[]
    for l in t.split('\n'):
        if l.startswith('fn f'): o+=[calls(l),calls(none(l).replace('(','n(',1))]
        else: o.append(calls(l))
    return '\n'.join(o)
if __name__=='__main__':
    K,lo,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); M=(sys.argv+['premnest35'])[4]; sys.argv=['x',K]; import stage35,importlib; premnest35=importlib.import_module(M)
    from concurrent.futures import ThreadPoolExecutor as E
    def bad(L):
        k=set()
        for x in L:
            if x.get('carried_lacks') or x.get('carried_changed'): k.add('漏れの印')
            if x.get('carried_unreached'): k.add('動かない腕の印')
            if 'inside' in x and not x['not_carried'] and not x['passed']: k.add(x['refused'])
            if 'call' in x and x.get('passed') is False and not x.get('by_premises','?'): k.add('段1 '+x['refused'])
        return k
    def one(s):
        t=premnest35.prog(s); a=bad(stage35.one((s,t))[2])
        if not a: return s,a,None,0,''
        _,r,L,e=stage35.one((s,rewrite(t))); return s,a,bad(L),r,e
    B,A,Z=collections.Counter(),collections.Counter(),{}
    with E(4) as ex:
        for s,a,b,r,e in ex.map(one,range(lo,lo+n)):
            B.update(a); A.update(b or ()); [Z.setdefault(k,s) for k in b or ()]
            if 'P3-UNKNOWN-TYPE' in e or 'P2-' in e or 'P11-' in e or 'P5-' in e: print('書換えの誤り',s,e[:150])
    print('前（本数）',dict(B)); print('後（本数）',dict(A),Z)
