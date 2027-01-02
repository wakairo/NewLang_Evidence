"""breach.py [NEW [NEVER]] [--write DIR]: a caller breaks exactly one thing that the body of a function takes for granted (#2596, stage 1).
  act    what the body does with its first owner (a, m, d) and with the ptr b of a second one that it is given too: read | write | end | part (ends the page, hands the Domain back) | remake | pair (a ref to a is open while b is written, one Domain) | after (ends the page of a, then reads b, one Domain) | close (only ends a Domain that nothing stands under)
  pack   parts | keep (the owner comes as a struct);  depth  0, 1, 2 functions between;  arm  plain | the act stands in one arm of a choice
  breach none | stale (a from before the page was made again) | dom (the Domain of the other owner) | mem (the Allocation of the other owner) | right (a ptr that only reads) | same (b is a) | more (another live page stands under the Domain) | dead (b was ended before)
Truth is the table NEED below: what each act needs (pair does not need two different pages: refs of one shared loan may name the same place). Only the calls that stand in `go` are asked, because a function in between asks its own calls about parameters that nobody knows. A breach of something that the act does not need makes a right program."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,json
from concurrent.futures import ThreadPoolExecutor
NEED={'read':{'stale','dom'},'write':{'stale','dom','right'},'end':{'stale','dom','mem','more'},'part':{'stale','dom','mem'},'remake':{'stale','dom'},'pair':{'stale','dead'},'after':{'stale','same','dead','mem'},'close':{'more'}}
ONE=('pair','after')   # b stands under the Domain d as well
BR=('none','stale','dom','mem','right','same','more','dead')
def possible(act,br):
    if act in ONE: return br in('none','stale','same','dead','right','mem')
    if act=='close': return br in('none','more')
    return br in('none','stale','dom','mem','right','more')
TOP='''struct Page { no: u8 }
struct Keep { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
'''
def body(act,arm):
    k='Keep { at: a, mem: m, life: d }'
    W='loan_read(d) { |s| let w = ref_from_ptr(write, a, s); store(w@no, u8(8)) }; '
    t={'read':'loan_read(d) { |s| let r = ref_from_ptr(read, a, s); let v = read(r@no); unit }; ','write':W,
       'pair':'loan_read(d) { |s| let r = ref_from_ptr(read, a, s); let w = ref_from_ptr(write, b, s); store(w@no, read(r@no)) }; '}
    if act in t: return ('Keep',(f'if (c) {{ {t[act][:-2]} }} else {{ unit }}; ' if arm else t[act])+k)
    D='let e = loan_exclusive_read(d) { |x| destroy(a, x) }; '
    if act=='end': return 'unit',D+'deallocate(m, erase_slot<Page>(e)); finalize_domain(d); unit'
    if act=='part': return 'LifetimeDomain',D+'deallocate(m, erase_slot<Page>(e)); d'
    if act=='after': return 'LifetimeDomain',D+'deallocate(m, erase_slot<Page>(e)); loan_read(d) { |s| let r = ref_from_ptr(read, b, s); let v = read(r@no); unit }; d'
    if act=='remake': return 'Keep',D+'let n = loan_read(d) { |s| initialize(e, Page { no: u8(5) }, s) }; Keep { at: n, mem: m, life: d }'
    return 'unit','finalize_domain(d); unit'
def make(x):
    act,pack,depth,arm,br=x; R,B=body(act,arm); two=act in ONE
    if act=='close': P='c: bool, d: LifetimeDomain'; A='c, d'
    elif pack=='keep': P='c: bool, k: Keep'+(', b: ptr<Page>' if two else ''); A='c, k'+(', b' if two else ''); B='let Keep { at: a, mem: m, life: d } = k; '+B
    else: P='c: bool, a: ptr<Page>, m: Allocation, d: LifetimeDomain'+(', b: ptr<Page>' if two else ''); A='c, a, m, d'+(', b' if two else '')
    t=TOP+f'fn f0({P}) -> {R} {{ {B} }}\n'+''.join(f'fn f{i}({P}) -> {R} {{ f{i-1}({A}) }}\n' for i in range(1,depth+1))+'export(c) fn go(c: bool) -> u8 {\n'
    al=lambda i,life,fail:f'    let g{i} = match try_allocate_one<Page>() {{ None => {{ {fail}return u8(255); }}, Some(x) => {{ x }}, }}; let OneBacking {{ allocation: m{i}, raw: w{i} }} = g{i}; {f"let d{i} = lifetime_domain(); " if life==i else ""}let s{i} = into_slot<Page>(w{i}); let a{i} = loan_read(d{life}) {{ |s| initialize(s{i}, Page {{ no: u8({i}) }}, s) }};\n'
    end=lambda a,m,d,fin:f'let z{a} = loan_exclusive_read({d}) {{ |x| destroy({a}, x) }}; deallocate({m}, erase_slot<Page>(z{a})); '+(f'finalize_domain({d}); ' if fin else '')
    share=two or br=='more'; t+=al(1,1,'')+al(2,1 if share else 2,end('a1','m1','d1',True)); a,m,d,b='a1','m1','d1','a2'; live2=True
    if br=='stale': t+='    let q = loan_exclusive_read(d1) { |x| destroy(a1, x) }; let a3 = loan_read(d1) { |s| initialize(q, Page { no: u8(6) }, s) };\n'
    cur='a3' if br=='stale' else 'a1'
    if br=='right': t+='    let a4 = loan_read(d1) { |s| let r = ref_from_ptr(read, a1, s); ptr_from_ref(r) };\n'; a='a4'
    if br=='dom': d='d2'
    if br=='mem': m='m2'
    if br=='same': b='a1'
    if br=='dead': t+='    '+end('a2','m2','d1',False)+'\n'; live2=False
    o1,o2={'m':'m1','d':'d1'},{'m':'m2','d':'d1' if share else 'd2'}
    if br=='mem': o2['m']='m1'
    if br=='dom': o2['d']='d1'
    if act=='close':
        # the Domain of owner 1 is closed after its page was ended (more: the second page still stands there)
        t+='    '+end('a1','m1','d1',False)+f'let r = f{depth}(c, d1); '+('' if br=='more' else end('a2','m2','d2',True))+'u8(0)\n}\n'
        return t
    args=(f'Keep {{ at: {a}, mem: {m}, life: {d} }}' if pack=='keep' else f'{a}, {m}, {d}')+(f', {b}' if two else ''); t+=f'    let r = f{depth}(c, {args}); '
    if R=='Keep':
        t+='let Keep { at: u, mem: v, life: w } = r; '+end('u','v' if br!='mem' else 'm1','w',not(live2 and share))
        if live2: t+=end('a2','v' if br=='mem' else o2['m'],'w' if share else o2['d'],True)
    elif R=='LifetimeDomain': t+=(end('a2',o2['m'],'r' if share else o2['d'],share or True) if live2 else 'finalize_domain(r); ')+('' if share or not live2 else 'finalize_domain(r); ')
    elif live2: t+=end('a2',o2['m'],o2['d'],True) if br!='more' else ''
    return t+'u8(0)\n}\n'
def good(x): return x[4] not in NEED[x[0]]
def every():
    for x in itertools.product(NEED,('parts','keep'),(0,1,2),(0,1),BR):
        if not possible(x[0],x[4]) or x[3] and x[0] not in('read','write','pair') or x[1]=='keep' and x[0]=='close': continue
        yield x
def one(x):
    import calls as K
    with tempfile.TemporaryDirectory() as dd:
        f=os.path.join(dd,'a.nl'); open(f,'w').write(make(x)); p=subprocess.run([NEW,'--check',f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); r=subprocess.run([NEW,'--audit-summaries',f],capture_output=True,text=True)
    J=[json.loads(l) for l in r.stdout.split('\n') if l[:1]=='{']; c=[l for l in J if 'by_premises' in l and l['from']=='go' and re.fullmatch(r'f\d',l['call'])]; no=sorted({z if isinstance(z,str) else ' : '.join(map(str,z)) for l in c for z in (l.get('premises_not_held') or [])}|{l['by_premises'] for l in c if l['by_premises'] and not l.get('premises_not_held')}); line=re.search(r'a\.nl:(\d+):',p.stderr)
    return x,'ok' if p.returncode==0 else m[1] if m else f'exit {p.returncode}',len(c),no,int(line[1]) if line else 0
if __name__=='__main__':
    A=sys.argv[1:]
    if '--write' in A: d=pathlib.Path(A[1]); d.mkdir(parents=True,exist_ok=True); [(d/('.'.join(map(str,x))+('.right' if good(x) else '.wrong')+'.nl')).write_text(make(x)) for x in every()]; sys.exit()
    NEW=os.path.abspath(A[0]); R=[*ThreadPoolExecutor(4).map(one,every())]; N=collections.Counter; G=[t for t in R if good(t[0])]; B=[t for t in R if not good(t[0])]
    print('right',len(G),'accepted',sum(t[1]=='ok' for t in G),N(t[1] for t in G if t[1]!='ok').most_common(4)); print('wrong',len(B),'ACCEPTED',[t[0] for t in B if t[1]=='ok'])
    miss=[t for t in B if not t[3]]; print('wrong, no call says that a premise does not hold:',len(miss),N((t[0][0],t[0][4],t[1],'calls asked' if t[2] else 'no call reached') for t in miss).most_common(12)); sh=N((t[0][0],t[0][4],tuple(t[3])[:1]) for t in B if t[3]); print('said:'); [print('  ',n,*k) for k,n in sorted(sh.items())]
    open_=[t for t in G if t[3]]; print('right, yet a premise does not hold (only the body is opened):',len(open_),N((t[0][0],t[0][4],tuple(t[3])[:1]) for t in open_).most_common(12))
