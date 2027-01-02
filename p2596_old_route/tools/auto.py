"""report (or --go: fold) locals that keep their first constant, and fields that nothing ever sets"""
import sys,re,glob,collections as C; sys.path.insert(0,'/tmp/o'); import pe
K={'false':'F__','true':'T__','NULL':'N__','0':'Z__'}
files=sorted(glob.glob('src/*.c')+glob.glob('src/*.h')+glob.glob('include/newlang/*.h'))
def locals_(go):
    for p in files:
        f=pe.F(p); t=f.t; hit=0; depth=0
        for i in range(2,len(t)-1):
            if t[i]=='{': depth+=1
            elif t[i]=='}': depth-=1
            if depth and (t[i] in K or re.match(r'NL_[A-Z_0-9]+$',t[i])) and t[i-1]=='=' and t[i+1] in(';',',') and re.match(r'[a-z_]\w*$',t[i-2]) and t[i-3] not in('.','->',']'):
                nm=t[i-2]; st=f.left(i-3,{';','{','}'}); 
                if t[st]=='(' or '(' in t[st+1:i] or t[st+1] in('for','case') : continue
                if not re.match(r'^(const |static )*(bool|size_t|unsigned|int|NL\w+|[A-Z]\w+|struct \w+) ',' '.join(t[st+1:i])) or t[st+1]=='return': continue
                e=f.block_end(i); u=[k for k in range(i+1,e) if t[k]==nm and t[k-1] not in('.','->')]
                if nm in("bad","invalid") or any(t[k+1] in('=','|=','&=','+=','-=','++','--','*=') or t[k-1] in('&','++','--') for k in u): continue
                print('local',p,nm,t[i],len(u)); 
                if go: t[i]=K.get(t[i],'C__'+t[i]); hit=1
        if hit: f.fold(); f.rest(); [print('  ',p,*l) for l in f.log]; open(p,'w').write(f.text())
def fields():
    decl=C.defaultdict(set); wr=C.defaultdict(list); rd=C.Counter()
    for p in files:
        f=pe.F(p); t=f.t
        for i in range(len(t)-2):
            if t[i] in('struct','union') and (t[i+1]=='{' or t[i+2]=='{'):
                b=i+1 if t[i+1]=='{' else i+2; e=f.match(b); k=b+1
                while k<e:
                    z=f.right(k,{';'}); ty=' '.join(t[k:z])
                    if '{' not in ty and '(' not in ty:
                        for q in range(k+1,z+1):
                            if t[q] in(',',';') and re.match(r'[a-z]\w*$',t[q-1]): decl[t[q-1]].add(t[k] if t[k]!='const' else t[k+1])
                            elif t[q]=='[' : decl[t[q-1]].add('array')
                    k=z+1
            if re.match(r'[a-z]\w*$',t[i]) and i and t[i-1] in('.','->'):
                n=t[i+1]
                if t[i-1]=='.' and t[i-2] in('{',','): 
                    wr[t[i]].append((p,' '.join(t[i+2:f.right(i+2,{',','}'})]),'d'))
                elif n in('=','|=','&=','+=','-=','++','--','[','.') : wr[t[i]].append((p,' '.join(t[i+2:f.right(i+2,{';',',',')',']'})]),n))
                else:
                    a=f.prim(i)
                    if t[a-1]=='&' or t[a-1] in('++','--'): wr[t[i]].append((p,'&','&'))
                    else: rd[t[i]]+=1
    for n in sorted(decl):
        if 'array' in decl[n]: continue
        w=[x for x in wr[n] if not(x[1] in('false','NULL','0') or x[1].endswith(('. '+n,'-> '+n)) )]
        if not w: print('field',n,'|'.join(sorted(decl[n])),'writes',sorted({x[1] for x in wr[n]}),'reads',rd[n])
        elif not rd[n] and '-w' in sys.argv: print('write-only',n,'|'.join(sorted(decl[n])),len(w))
if '-f' not in sys.argv: locals_('--go' in sys.argv)
fields()
