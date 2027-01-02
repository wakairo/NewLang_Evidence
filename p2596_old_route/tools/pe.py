"""Partial evaluation of C text: substitute expressions that are constant and fold what depends on them.
usage: pe.py SPEC...   (in the repo root; every src/*.c src/*.h)
 call:NAME=F|T|N|0    every call NAME(...) is the constant      field:NAME=..  every X->NAME / X.NAME
 name:FILE:FUNC:NAME=..  a local name in one function          param:FUNC:IDX=..  drop a parameter
 rx:REGEX=F  text, whole-token sequence written with spaces     stmt:REGEX  delete statements that match"""
import re,sys,glob
T=re.compile(r'(?P<ws>(?:\s+|/\*.*?\*/|//[^\n]*|^[ \t]*\#(?:[^\n\\]|\\.|\\\n)*)*)(?P<t>"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|[A-Za-z_]\w*|\d[\w.]*|->|\+\+|--|<<=|>>=|&&|\|\||[-+*/%&|^=!<>]=|<<|>>|\.\.\.|.|$)',re.S|re.M)
LIT={'F':'F__','T':'T__','N':'N__','0':'Z__'}
class _B(dict):
    def __contains__(s,k): return dict.__contains__(s,k) or k.startswith('C__')
    def get(s,k,d=None): return k[3:] if k.startswith('C__') else dict.get(s,k,d)
    def __getitem__(s,k): return s.get(k)
class _L(dict):
    def __missing__(s,k): return 'C__'+k
LIT=_L(LIT)
BACK=_B({'F__':'false','T__':'true','N__':'NULL','Z__':'0'})
B=set('? : , ; ) ] }'.split()); LB=set('( [ { } ; , ? : = return |= &= && || case'.split())|{'else','do'}
class F:
    def __init__(s,p,txt=None):
        s.p=p; x=txt if txt is not None else open(p).read(); s.t=[];s.w=[];i=0
        while i<len(x):
            m=T.match(x,i); s.w.append(m['ws']); s.t.append(m['t']); i=m.end()
            if m['t']=='' : break
        s.orig=x; s.log=[]
    def text(s): return ''.join(a+BACK.get(b,b) for a,b in zip(s.w,s.t))
    def match(s,i):
        o=s.t[i]; c={'(':')','[':']','{':'}'}[o]; d=0
        for j in range(i,len(s.t)):
            if s.t[j]==o: d+=1
            elif s.t[j]==c:
                d-=1
                if not d: return j
    def rmatch(s,i):
        c=s.t[i]; o={')':'(',']':'[','}':'{'}[c]; d=0
        for j in range(i,-1,-1):
            if s.t[j]==c: d+=1
            elif s.t[j]==o:
                d-=1
                if not d: return j
    def cut(s,a,b,keepws=True):   # [a,b)
        if a>=b: return
        w=s.w[a]
        if '#' in ''.join(s.w[a+1:b]): 
            pp=[x for x in s.w[a+1:b] if '#' in x]; s.log.append(('PP in deleted text',pp[0][:60]))
        calls=[s.t[k] for k in range(a,b-1) if s.t[k+1]=='(' and re.match(r'(host|fail|closure_status|expression|register|check_)',s.t[k])]
        del s.t[a:b]; del s.w[a:b]
        if keepws and a<len(s.w): s.w[a]=(w if '/*' not in w or '/*' in w else w) if s.w[a].strip()=='' else s.w[a]
    def eff(s,a,b):
        for k in range(a,b-1):
            if s.t[k+1]=='(' and re.match(r'(host|fail|expression|block|register|check|walk|source|capture|complete|prove|issue)',s.t[k]): s.log.append(('EFFECT dropped',' '.join(s.t[a:b])[:160])); return
    def right(s,i,stop):
        while s.t[i] not in stop:
            if s.t[i] in '([{' and s.t[i]: i=s.match(i)
            i+=1
        return i
    def left(s,i,stop):
        while i>=0 and s.t[i] not in stop:
            if s.t[i] and s.t[i] in ')]}': i=s.rmatch(i)
            i-=1
        return i
    def stmt(s,i):  # end (exclusive) of the statement at i
        t=s.t[i]
        if t=='{': return s.match(i)+1
        if t=='if':
            e=s.stmt(s.match(i+1)+1)
            return s.stmt(e+1) if s.t[e]=='else' else e
        if t in('for','while','switch'): return s.stmt(s.match(i+1)+1)
        if t=='do': return s.match(s.stmt(i+1)+1)+2
        if t in('case','default'): return s.stmt(s.right(i,{':'})+1)
        return s.right(i,{';'})+1
    def block_end(s,i):
        d=0
        for j in range(i,len(s.t)):
            if s.t[j]=='{': d+=1
            elif s.t[j]=='}':
                d-=1
                if d<0: return j
        return len(s.t)
    def prim(s,i):  # first token of the postfix expression whose last token is i
        while True:
            if s.t[i] in(')',']'):
                i=s.rmatch(i)
                if re.match(r'\w',s.t[i-1]) or s.t[i-1]in(')',']'): i-=1;continue
                if s.t[i]=='[': i-=1; continue
                return i
            if s.t[i-1] in('.','->') : i-=2; continue
            return i
    def unparen(s,a):
        """( X ) at a: drop if not needed"""
        if s.t[a]!='(' : return False
        if re.match(r'\w',s.t[a-1]) and s.t[a-1]!='return' or s.t[a-1] in(')',']'): return False
        b=s.match(a); d=0; ops=set(); k=a+1
        while k<b:
            if s.t[k] in '([{': k=s.match(k)
            elif s.t[k] in('||','&&','?',',','=','==','!=','<','>','<=','>=','+','-','*','/','%','&','|','!','<<','>>','^'): ops.add(s.t[k])
            k+=1
        pre,post=s.t[a-1],s.t[b+1]
        if s.t[a+1]in('{',) or not ops and b==a+2 and re.match(r'[A-Za-z_]',s.t[a+1]) and not s.t[a+1].endswith('__') and not (pre in LB|{'!'} and (post in B or post in('&&','||'))): return False
        ok=False
        if not ops: ok= pre in LB|{'!'} and (post in B or post in('&&','||'))
        elif pre in LB and (post in B or post in('&&','||')):
            lv=3 if '?' in ops or ',' in ops or '=' in ops else 2 if '||' in ops else 1 if '&&' in ops else 0
            nb=[1 if '&&' in(pre,post) else 2 if '||' in(pre,post) else 3]
            n=nb[0]
            ok= lv==0 or n==3 and lv<3 and post!='?' and pre!='?' or lv==n and lv<3 or (pre,post)==('(',')') and lv<3
        if ok: s.cut(b,b+1); s.cut(a,a+1); return True
        return False
    def step(s,i):
        t=s.t; v=t[i]; p,n=t[i-1],t[i+1]; tr=v=='T__'
        def setv(k,x): t[k]=x
        if v.startswith('C__'):
            for q,o in((n,i+2),(p,i-2)):
                if q in('==','!=') and re.match(r'(C__)?NL_[A-Z]',t[o]) :
                    a,b=min(i,o),max(i,o); t[a]='T__' if (q=='==')==(t[o].replace('C__','')==v[3:]) else 'F__'; s.cut(a+1,b+1,False); return True
            if not(p=='=' and re.match(r'[A-Za-z_]',t[i-2]) and n in(';',',')): return False
        if p=='!': t[i]='F__' if tr else 'T__'; s.cut(i-1,i); return True
        for q,o in((n,i+2),(p,i-2)):
            if q in('==','!=') and v=='N__' and t[o]=='NULL':
                a,b=min(i,o),max(i,o); w=s.w[a]; t[a]='T__' if q=='==' else 'F__'; s.cut(a+1,b+1,False); return True
            if q in('==','!=') and v=='Z__' and t[o] in('0',) :
                a,b=min(i,o),max(i,o); t[a]='T__' if q=='==' else 'F__'; s.cut(a+1,b+1,False); return True
            if q in('==','!=') and v in('F__','T__') and t[o] in('false','true'):
                a,b=min(i,o),max(i,o); t[a]='T__' if (q=='==')==(t[o]==BACK[v]) else 'F__'; s.cut(a+1,b+1,False); return True
        for q,o in((n,i+2),(p,i-2)):
            if v=='Z__' and q in('==','!=','<','>','<=','>=') and re.match(r'\d+$',t[o]) and t[o-1 if o<i else o+1] in B|LB|{'&&','||'}:
                x,y=(0,int(t[o])) if o>i else (int(t[o]),0); a=min(i,o)
                t[a]='T__' if eval(f'{x}{q}{y}') else 'F__'; s.cut(a+1,a+3,False); return True
        if n in('==','!=') and v in BACK and t[i+2] in BACK and v[:2]!='C_' and t[i+2][:2]!='C_' and p in LB|{'&&','||'} and t[i+3] in B|{'&&','||'}:
            t[i]='T__' if (v==t[i+2])==(n=='==') else 'F__'; s.cut(i+1,i+3,False); return True
        if p=='?' and n==':' and t[i+2]==v and t[i+3] in B:
            a=s.left(i-2,LB-{'&&','||'}); s.cut(a+1,i); s.cut(a+2,a+4); return True
        if p=='=' and n==';' and v=='N__' and t[i+2]==t[i-2] and t[i+3] in(';','!='):
            a=s.left(i-1,{'('}); 
            if t[a-1]=='for': s.drop(a-1,s.stmt(a-1)); return True
        if v=='Z__' and n=='>' and t[i+2]=='0' or v=='Z__' and p=='<' and t[i-2]=='0' :
            a=i if n=='>' else i-2; t[a]='F__'; s.cut(a+1,a+3,False); return True
        if p=='(' and n==')' and not(re.match(r'\w',t[i-2]) and t[i-2]!='return') and t[i-2] not in(')',']'):
            s.cut(i+1,i+2); s.cut(i-1,i); return True
        if n=='&&' and p in LB:
            if tr: s.cut(i,i+2); s.fix(i); return True
            e=s.right(i+2,B|{'||'}); s.cut(i+1,e,False); t[i]='F__'; return True
        if p=='&&' and (n in B or n in('||','&&')):
            if tr: s.cut(i-1,i+1,False); s.fix(i-2); return True
            a=s.left(i-2,LB-{'&&'}); s.eff(a+1,i); s.cut(a+1,i); t[a+1]='F__'; return True
        if n=='||' and p in LB-{'&&'}:
            if not tr: s.cut(i,i+2); s.fix(i); return True
            e=s.right(i+2,B); s.cut(i+1,e,False); return True
        if p=='||' and n in B:
            if not tr: s.cut(i-1,i+1,False); s.fix(i-2); return True
            a=s.left(i-2,LB-{'&&','||'}); s.eff(a+1,i); s.cut(a+1,i); return True
        if n=='?' and p in LB-{'&&','||'}:
            j=i+2; d=0
            while d or t[j]!=':':
                if t[j]=='?': d+=1
                elif t[j]==':': d-=1
                elif t[j] in '([{' : j=s.match(j)
                j+=1
            e=s.right(j+1,B-{'?',':'}) ; 
            # an enclosing ?: may end us with ':'
            k=j+1;d=0
            while k<e:
                if t[k]=='?':d+=1
                elif t[k]==':':
                    if not d: break
                    d-=1
                elif t[k] in '([{': k=s.match(k)
                k+=1
            if tr: s.cut(j,k,False); s.cut(i,i+2)
            else: s.cut(i,j+1)
            s.fix(i); return True
        if p=='(' and n==')' and t[i-2]=='if':
            a=i-2; th=i+2; e=s.stmt(th); has=t[e]=='else'; ee=s.stmt(e+1) if has else e; pe=t[a-1]=='else'
            if not tr:
                if has: s.cut(a,e+1); s.unblock(a,pe)
                elif pe: s.cut(a-1,e)
                else: s.drop(a,e)
            else:
                if has: s.cut(e,ee,False)
                s.cut(a,th); s.unblock(a,pe)
            return True
        if n in(';',',') and p in('|=','&='):
            a=s.left(i,{';','{','}',')',':'}) 
            if (p=='|=')!=tr: s.cut(a+1,i+2); return True
            return False
        if p=='=' and v in('F__','N__','Z__') and t[i-3]=='.' and t[i-4]in('{',',') and n in(',','}'):
            s.cut(i-3,i+(2 if n==',' else 1)); return True
        if p=='=' and re.match(r'[A-Za-z_]',t[i-2]) and n in(';',','):
            nm=t[i-2]; a=s.left(i-3,{';','{','}',',',')'}) ; 
            st=s.left(i-3,{';','{','}'})
            decl=re.match(r'^(const |static )*(bool|size_t|unsigned|int|[A-Z]\w+|struct \w+) ',' '.join(t[st+1:i])) 
            if decl and t[i-3] not in('.','->'):
                e=s.block_end(i); uses=[k for k in range(i+1,e) if t[k]==nm and t[k-1] not in('.','->')]
                if v.startswith('C__'):
                    if any(t[k+1] in('=','|=') or t[k-1]=='&' for k in uses): return False
                    cmp=[k for k in uses if t[k+1] in('==','!=') or t[k-1] in('==','!=')]
                    for k in cmp: t[k]=v
                    if len(cmp)<len(uses): t[i]=v[3:]; return bool(cmp)
                if any(t[k+1] in('=','|=','&=','++','--','+=') or t[k-1] in('&','++','--') for k in uses):
                    return False
                for k in uses:
                    if t[k-1]=='*' and v=='N__': s.log.append(('DEREF of null',nm)); return False
                for k in uses: t[k]=v
                if t[st+1]!='' and t[a]==',' : s.cut(a,i+1)       # one of several
                elif n==',':                                      # first of several
                    star=0
                    k=i-2
                    while t[k-1]=='*': k-=1
                    s.cut(k,i+2)
                else: s.cut(st+1,i+2)
                return True
        return False
    def drop(s,a,e):
        """delete the statement [a,e), and a control statement that had only it"""
        while s.t[a-1]==')' :
            o=s.rmatch(a-1); k=s.t[o-1]
            if k=='if' and s.t[e]=='else': s.cut(a,e); s.t.insert(a,'{'); s.t.insert(a+1,'}'); s.w[a:a]=[' ',''] ; s.log.append(('empty then',)); return
            if k not in('if','for','while'): break
            a=o-1
            if s.t[a-1]=='else': a-=1; break
        if s.t[a-1]=='else': a-=1
        elif s.t[a-1]=='{' and s.t[e]=='}' :
            o=a-1
            if s.t[o-1]==')' and s.t[s.rmatch(o-1)-1] in('if','for','while') and not(s.t[s.rmatch(o-1)-1]=='if' and s.t[e+1]=='else'):
                return s.drop(o,e+1)
            if s.t[o-1]=='else': return s.cut(o-1,e+1)
        s.cut(a,e)
    def hosts(s):
        go=False;i=0
        while i<len(s.t)-3:
            if s.t[i]=='host' and s.t[i+1]=='(':
                a=s.right(i+2,{','})+1
                if s.t[a] in('NL_CHECK_OK','C__NL_CHECK_OK') and s.t[a+1]==',': e=s.match(i+1); s.t[i]='T__'; s.cut(i+1,e+1,False); go=True
            i+=1
        return go
    def dead(s):
        i=0;go=False
        while i<len(s.t):
            if s.t[i] in('return','goto','continue','break') and s.t[i-1] in(';','{','}',':') and not(s.t[i-1]==':' and s.t[i-3]=='?'):
                e=s.right(i,{';'})+1; k=e
                while '#' not in s.w[k] and s.t[k] not in('}','case','default','') and not(re.match(r'[a-z]\w*$',s.t[k]) and s.t[k+1]==':'): k=s.stmt(k)
                if k>e and '#' not in ''.join(s.w[e:k+1]): s.cut(e,k); go=True
            if s.t[i]=='{' and i and s.t[i-1] in(';','}','{') and not(s.t[i-1]=='{' and s.t[i-2] in(',','=')):
                b=s.match(i); k=b-1
                if s.t[k]==';':
                    a=s.left(k-1,{';','}','{',')','else',':'})
                    if s.t[a]!=')' and s.t[a]!='else' and s.t[a+1] in('return','goto') and s.t[a]!=':':
                        e=b+1
                        while '#' not in s.w[e] and s.t[e] not in('}','case','default','') and not(re.match(r'[a-z]\w*$',s.t[e]) and s.t[e+1]==':'): e=s.stmt(e)
                        if s.t[e]=='}' and '#' not in ''.join(s.w[b+1:e+1]): s.cut(b,e); s.cut(i,i+1); go=True; continue
            i+=1
        return go
    def same(s):
        """if (c) return K; return K;   and   for (...) continue;"""
        t=s.t; go=False; i=0
        EFF=r'(host|fail|expression|block|register|check|walk|source|capture|complete|prove|issue|nl_sem_(?!ref|valid)|nl_\w+_(finish|create|change|seal|event|before|after))'
        while i<len(t)-4:
            if t[i]=='if' and t[i+1]=='(' and t[i-1]!='else':
                j=s.match(i+1)+1
                if t[j]=='return' and re.match(r'(false|true|NULL|0|NL_[A-Z_]+|INVALID|\w__.*)$',t[j+1]) and t[j+2]==';' and t[j+3]=='return' and BACK.get(t[j+4],t[j+4])==BACK.get(t[j+1],t[j+1]) and t[j+5]==';':
                    cs=[t[k] for k in range(i+2,j) if t[k+1]=='(' and re.match(EFF,t[k])] or [1 for k in range(i+2,j-1) if t[k] in('=','++','--','|=','+=')]
                    if not cs and '#' not in ''.join(s.w[i:j+6]): s.cut(i,j+3); go=True; i=max(0,i-60); continue
            if t[i]=='if' and t[i+1]=='(' and t[i-1]!='else':
                j=s.match(i+1)+1
                if t[j]=='{' and t[j+1]=='return' and re.match(r'(false|true|NULL|0|NL_[A-Z_]+|INVALID|\w__.*)$',t[j+2]) and t[j+3]==';' and t[j+4]=='}' and t[j+5]=='return' and t[j+6]==t[j+2] and '#' not in ''.join(s.w[j:j+5]): s.cut(j+4,j+5); s.cut(j,j+1); go=True; continue
            if t[i]=='for' and t[i+1]=='(':
                j=s.match(i+1)+1
                if t[j:j+2]==['continue',';'] or t[j:j+4]==['{','continue',';','}']: s.drop(i,s.stmt(i)); go=True; continue
            i+=1
        return go
    def unblock(s,a,after_else):
        """the statement at a stands alone now: open its braces if nothing is declared in it"""
        if s.t[a]!='{' : return
        b=s.match(a)
        if after_else: return
        k=a+1; dec=False
        while k<b:
            e=s.stmt(k); x=' '.join(s.t[k:min(e,k+6)])
            if re.match(r'(const|static|bool|size_t|unsigned|int|char|struct|uint\w+) ',x) or re.match(r'[A-Z]\w+ \*?( ?\*)* ?(const )?[a-z]\w* (=|;|,|\[)',x): dec=True
            k=e
        if dec: s.log.append(('block kept',' '.join(s.t[a:a+10]))); return
        s.cut(b,b+1,False); s.cut(a,a+1)
    def fix(s,i):
        for _ in range(3):
            a=i
            # innermost enclosing paren
            d=0;k=i
            while k>0 and i-k<400:
                if s.t[k] in')]}' and s.t[k] and k!=i: k=s.rmatch(k)
                elif s.t[k]=='(': break
                elif s.t[k] in(';','{','}'): k=0;break
                k-=1
            if k>0 and s.unparen(k): i=k
            else: break
        if i<len(s.t) and s.t[i]=='(': s.unparen(i)
    def fold(s):
        go=True
        while go:
            go=False; i=0
            while i<len(s.t):
                if s.t[i] in BACK and s.step(i): go=True; i=max(0,i-6); continue
                i+=1
            if s.hosts() or s.dead() or s.same(): go=True
    def rest(s):
        for i,t in enumerate(s.t):
            if t in BACK:
                a=max(0,i-9); print(f'   left {s.p}:{sum(w.count(chr(10)) for w in s.w[:i+1])+1}:',' '.join(BACK.get(x,x) for x in s.t[a:i+8]))
def run(specs,files=None):
    fs=[F(p) for p in(files or sorted(glob.glob('src/*.c')+glob.glob('src/*.h')+glob.glob('include/newlang/*.h')))]
    for sp in specs:
        k,r=sp.split(':',1); cnt=0
        if k=='call':
            nm,v=r.rsplit('=',1)
            for f in fs:
                i=0
                while i<len(f.t):
                    if f.t[i]==nm and f.t[i+1]=='(':
                        j=f.match(i+1)
                        isdef=f.t[j+1]in('{',) or re.match(r'\w|\*',f.t[i-1]) and f.t[i-1] not in('return','else')
                        if f.t[i-1]=='*' : isdef=f.t[j+1] in('{',';') and not f.t[i-2] in(')','=')
                        if not isdef: f.t[i]=LIT[v]; f.cut(i+1,j+1,False); cnt+=1
                    i+=1
        elif k=='field':
            nm,v=r.rsplit('=',1)
            for f in fs:
                i=0
                while i<len(f.t):
                    if f.t[i]==nm and f.t[i-1] in('.','->'):
                        if f.t[i-2] in('{',','):   # designator
                            if f.t[i+1]=='=' :
                                e=f.right(i+2,{',','}'}); val=''.join(f.t[i+2:e]); src=val.endswith(nm)
                                if src or val in(BACK[LIT[v]],LIT[v]): f.cut(i-1,e+(f.t[e]==',')); cnt+=1; i-=1; continue
                                f.log.append(('field set',' '.join(f.t[i:e])))
                        else:
                            a=f.prim(i)
                            if f.t[i+1] in('=','|=','&='):
                                e=f.right(i+2,{',',';',')'}); val=''.join(f.t[i+2:e])
                                if f.t[e]==';' and f.t[a-1]in(';','{','}') and (val in(BACK[LIT[v]],LIT[v],'{0}') or val.endswith(nm)): f.cut(a,e+1); cnt+=1; i=a; continue
                                f.log.append(('field set',' '.join(f.t[a:e])))
                            elif f.t[i+1] in('->','[','++','--'): f.log.append(('field used',' '.join(f.t[max(0,a-3):i+6])))
                            elif f.t[a-1]=='&': f.log.append(('field address',' '.join(f.t[max(0,a-3):i+6])))
                            else: f.t[a]=LIT[v]; f.cut(a+1,i+1,False); i=a; cnt+=1
                    i+=1
        elif k=='param':
            fn,ix=r.split(':'); ix,v=ix.split('='); ix=int(ix); only=None
            if '@' in fn: only,fn=fn.split('@')
            bad=0
            for f in fs:
                if only and f.p!=only: continue
                i=0
                while i<len(f.t):
                    if f.t[i]==fn and f.t[i+1]=='(':
                        j=f.match(i+1); args=[];a=i+2
                        while a<j:
                            e=f.right(a,{',',')'}) if f.t[a] not in(')',) else a
                            args.append((a,e)); a=e+1
                        a,e=args[ix]; body=f.t[j+1]=='{'; proto=f.t[j+1]==';' and re.match(r'\w',f.t[a]) and a+1<e and re.match(r'[A-Za-z_*]',f.t[a+1]) and f.t[a+1] not in('&&',)
                        if not body and not proto and v!='-':
                            val=''.join(f.t[a:e])
                            if val not in(BACK[LIT[v]],LIT[v]): print('   ARG differs',f.p,fn,val); bad=1
                        if body:
                            nm=f.t[e-1]; z=f.match(j+1)
                            for q in range(j+1,z):
                                if f.t[q]==nm and f.t[q-1] not in('.','->'):
                                    if v=='-': print('   PARAM used',fn,nm); bad=1
                                    else: f.t[q]=LIT[v]
                        if ix+1<len(args): f.cut(a,args[ix+1][0])
                        elif ix: f.cut(a-1,e)
                        elif body or proto: f.t[a]='void'; f.cut(a+1,e,False)
                        else: f.cut(a,e)
                        cnt+=1
                    i+=1
            if bad: print('   ** nothing written'); return
        elif k=='name':
            fl,fn,x=r.split(':'); nm,v=x.split('=')
            for f in fs:
                if not f.p.endswith(fl): continue
                for i in range(len(f.t)):
                    if f.t[i]==fn and f.t[i+1]=='(' and f.t[f.match(i+1)+1]=='{':
                        a=f.match(i+1)+1;b=f.match(a)
                        for q in range(a,b):
                            if f.t[q]==nm and f.t[q-1] not in('.','->'): f.t[q]=LIT[v];cnt+=1
                        break
        elif k in('rx','stmt'):
            if k=='rx': r,v=r.rsplit('=',1)
            want=[x for x in T.findall(r)]; want=[x[1] for x in want if x[1]]
            for f in fs:
                i=0
                while i<len(f.t):
                    if f.t[i:i+len(want)]==want and f.t[i-1] not in('.','->'):
                        if k=='rx': f.t[i]=LIT[v]; f.cut(i+1,i+len(want),False)
                        else: f.cut(i,f.stmt(i)); i-=1
                        cnt+=1
                    i+=1
        print(sp,cnt)
    for f in fs:
        f.fold(); x=f.text()
        for l in f.log: print('  ',f.p,*l)
        f.rest()
        if x!=f.orig: open(f.p,'w').write(x)
if __name__=='__main__': run(sys.argv[1:])
