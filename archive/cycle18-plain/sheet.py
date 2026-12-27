import re
L=10**15
class P(Exception): pass
def solve(lines):
    cells={}
    for l in lines:
        n,b=l.split('=',1); cells[n.strip()]=b.strip()
    val={}; busy=set()
    def chk(n):
        if abs(n)>L: raise P('#LARGE')
        return n
    def tr(a,b): q=abs(a)//abs(b); return q if (a<0)==(b<0) else -q
    # the sheet's order: a cell is known when all that its code meets before the first stop is known
    def parse(b):
        t=re.findall(r'\d+(?:\.\d+)?|SUM|MIN|MAX|COUNT|[A-H]\d+|[-+*/():]',b); i=[0]
        def pk(): return t[i[0]] if i[0]<len(t) else ''
        def nx(): i[0]+=1; return t[i[0]-1]
        def un():
            x=nx()
            if x=='-': return ('neg',un())
            if x=='(': e=ex(); nx(); return e
            if x in('SUM','MIN','MAX','COUNT'): nx(); a=nx(); nx(); c=nx(); nx(); return (x,a,c)
            if x[0].isdigit():
                w,_,f=x.partition('.'); return ('n',int(w)*100+int((f+'00')[:2]))
            return ('c',x)
        def mu():
            a=un()
            while pk() in('*','/') and pk(): o=nx(); a=(o,a,un())
            return a
        def ex():
            a=mu()
            while pk() in('+','-') and pk(): o=nx(); a=(o,a,mu())
            return a
        return ex()
    # a value is a number or a text such as '#CYCLE'; an unknown stops the whole cell
    class NotYet(Exception): pass
    ast={n:parse(b) for n,b in cells.items() if b[0]!='"'}
    def ev(e):
        k=e[0]
        if k=='n': return e[1]
        if k=='c':
            if e[1] not in cells: return 0
            if e[1] not in ast: return '#VALUE'
            if e[1] not in val: raise NotYet
            return val[e[1]]
        if k=='neg': a=0; b=ev(e[1]); k='-'
        elif len(k)>1:
            f=lambda c:(int(c[1:]),ord(c[0])); (r1,c1),(r2,c2)=f(e[1]),f(e[2]); xs=[];s=0
            for r in range(r1,r2+1):
                for c in range(c1,c2+1):
                    n=chr(c)+str(r)
                    if n in ast:
                        if n not in val: raise NotYet
                        if isinstance(val[n],str): return val[n]
                        xs.append(val[n]); s+=val[n]
                        if k=='SUM' and abs(s)>L: return '#LARGE'
            return s if k=='SUM' else len(xs)*100 if k=='COUNT' else (min(xs) if k=='MIN' else max(xs)) if xs else 0
        else: a=ev(e[1]); b=ev(e[2])
        if isinstance(a,str): return a
        if isinstance(b,str): return b
        if k=='/' and b==0: return '#DIV/0'
        if k=='*' and abs(a)*abs(b)>=2**63: return '#LARGE'
        x={'+':lambda:a+b,'-':lambda:a-b,'*':lambda:tr(a*b,100),'/':lambda:tr(a*100,b)}[k]()
        return x if abs(x)<=L else '#LARGE'
    while True:
        new=0
        for n in ast:
            if n not in val:
                try: val[n]=ev(ast[n]); new=1
                except NotYet: pass
        if not new: break
    for n in ast: val.setdefault(n,'#CYCLE')
    if not cells: return ''
    R=max(int(n[1:]) for n in cells); C=max(ord(n[0])-65 for n in cells)+1
    def s(n):
        if n not in cells: return ('','l')
        if n not in ast: return (cells[n][1:-1],'l')
        v=val[n]
        return (v,'l') if isinstance(v,str) else (('-' if v<0 else '')+f'{abs(v)//100}.{abs(v)%100:02d}','r')
    g=[[s(chr(65+c)+str(r+1)) for c in range(C)] for r in range(R)]; w=[max(len(g[r][c][0]) for r in range(R)) for c in range(C)]
    return ''.join(' | '.join(t.rjust(w[c]) if a=='r' else t.ljust(w[c]) for c,(t,a) in enumerate(row))+'\n' for row in g)
def cases(r):
    def go(lines,room=3000,code=0,line=0):
        t='\n'.join(lines); o=list(solve(lines).encode()) if code==0 else None
        if code==0 and len(o)>room: return 'sheet_table',[('in','u8',list(t.encode())),('out','u8',[1]*room),('ref','usize',9),('ref','usize',9)],4,[o[:room],[room],[0]]
        return 'sheet_table',[('in','u8',list(t.encode())),('out','u8',[1]*room),('ref','usize',9),('ref','usize',9)],code,[o+[1]*(room-len(o)) if o is not None else None,[len(o)] if o is not None else None,[line]]
    yield go(['A1 = "Item"','B1 = "Price"','A2 = "Tea"','B2 = 3.50','A3="Cake"','B3 = 12','A4 = "All"','B4 = SUM(B2:B3) * 1.1 - -B2 / (2 + COUNT(A1:B3))'])
    yield go(['A1 = B1','B1 = C1 + 1','C1 = A1','D1 = A1 * 2','E1 = 1/0','F1 = E1+1','G1 = MIN(E1:F1)','H30 = MAX(A2:B9)'])
    yield go(['A1 = 999999999999','B1 = A1*A1','C1 = A1 * 100000','D1 = A1 * 10 + 9.99','E1 = "x"','F1 = E1','G1 = SUM(A1:A1)']); yield go([]); yield go(['','  '][:0])
    for bad,c,l in((['A1 = 1','x'],1,2),(['A1 = 1','','A1 = 2'],2,3),(['A1 = '],3,1),(['A1 = 1 +'],3,1),(['A1 = (1'],3,1),(['A1 = 1)'],3,1),(['A1 = "a'],3,1),(['A1 = "a" b'],3,1),(['A1 = 1.234'],3,1),(['A1 = 1234567890123'],3,1),(['A31 = 1'],1,1),(['I1 = 1'],1,1),(['A0 = 1'],1,1),(['A1 = SUM(B2:A1)'],3,1),(['A1 = SUM(1)'],3,1),(['A1 = SU(1)'],3,1),(['A1 = 1 2'],3,1),(['A1 = '+'('*70+'1'+')'*70],3,1),(['A1 1'],1,1),(['A1 = COUNTA(A1:A2)'],3,1)): yield go(bad,code=c,line=l)
    def ex(d):
        k=r.random()
        if d==0 or k<.3: return r.choice(['1','2.5','0','0.07','100','99999999','A1','B2','C3','D1','B1','A2','C1'])
        if k<.4: return '-'+ex(0)
        if k<.55: return '('+ex(d-1)+')'
        if k<.7: return r.choice(['SUM','MIN','MAX','COUNT'])+r.choice(['(A1:B2)','( A1 : A1 )','(B1:D3)','(A2:C2)'])
        return ex(d-1)+r.choice([' + ','-','*',' / '])+ex(d-1)
    for _ in range(70):
        ns=r.sample([c+str(k) for c in 'ABCD' for k in(1,2,3)],r.randint(1,8))
        yield go([f'{n}={ex(r.randint(0,3)) if r.random()<.85 else chr(34)+"abc"[:r.randint(0,3)]+chr(34)}' for n in ns],room=r.choice([3000,3000,40]))
