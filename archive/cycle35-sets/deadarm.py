"""deadarm.py NEW [OLD] [--write DIR]: one wrong act in an arm that never runs, and the same act in an arm that runs (#2596, before stage 3).
  act    oob | over | under | zero (a fault of numbers) | stale | dom | right (a ptr of an ended page, the Domain of another owner, a write through a ptr that only reads; each through a function) | deep (stale, one function further) | twice (a page ended twice) | keepit (an owner that nobody ends) | no (nothing wrong)
  why    how the arm is chosen: flag (a bool of the function) | less (a number of the function) | none (a match of a known sum) | loop (a body that turns zero times) | param (the callee chooses by a parameter that the caller knows) | field (by a field of a struct) | opt, opt2 (the callee takes an Option<ptr> and does the act to what is in it; None is given; opt2: a function between gives the None, F's deadarm35.nl)
  runs   dead | live.  A live one with a wrong act is wrong: it must be refused. A dead one is right when it runs, but the specification lets a definition be refused for it; so it is listed and compared with OLD.
Accepted programs are run with the sanitizers, and the audit must not say that something was lacking."""
import sys,os,re,json,itertools,pathlib,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
TOP='''struct Page { no: u8 }
struct Mode { on: bool, size: usize }
fn look(d: ref<read,LifetimeDomain>, a: ptr<Page>) -> u8 { let r = ref_from_ptr(read, a, d); read(r@no) }
fn put(d: ref<read,LifetimeDomain>, a: ptr<Page>) -> unit { let w = ref_from_ptr(write, a, d); store(w@no, u8(8)) }
fn look2(d: ref<read,LifetimeDomain>, a: ptr<Page>) -> u8 { look(d, a) }
'''
ACT={'no':'let q = n; unit','oob':'let q = loan_read(t) { |x| read(element(array_span(x), usize(9))) }; unit','over':'let q = big + usize(1); unit','under':'let q = n - usize(4); unit','zero':'let q = n / nil; unit',
 'deep':'let q = loan_read(d1) { |s| look2(s, a1) }; unit',
 'stale':'let q = loan_read(d1) { |s| look(s, a1) }; unit','dom':'let q = loan_read(d2) { |s| look(s, a3) }; unit','right':'loan_read(d1) { |s| put(s, a4) }; unit',
 'twice':'let q = loan_exclusive_read(d1) { |x| destroy(a1, x) }; unit','keepit':'let q = lifetime_domain(); unit'}
OWN={'deep','stale','dom','right','twice'}
def make(act,why,runs):
    live=runs=='live'; A=ACT[act]; t=TOP; B=''
    if why=='flag': B=f'let c = {str(live).lower()}; if (c) {{ {A} }} else {{ unit }};'
    if why=='less': B=f'if (n {">" if live else "<"} usize(2)) {{ {A} }} else {{ unit }};'
    if why=='none': B=f'let o = Option<u8>::{"Some(u8(1))" if live else "None"}; match o {{ None => {{ unit }}, Some(y) => {{ {A} }}, }};'
    if why=='field': B=f'let o = Mode {{ on: {str(live).lower()}, size: n }}; if (o@on) {{ {A} }} else {{ unit }};'
    if why=='loop': B=f'loop (i = usize(0)) {{ if (i < usize({int(live)})) {{ {A}; continue(i + usize(1)); }} else {{ break unit; }} }};'
    if why=='param':
        P=[('n','usize'),('big','usize'),('nil','usize'),('t','ref<read,Array<u8,4>>')]; D=A.replace('loan_read(t) { |x|','{ let x = t;')
        if act in OWN: P=[('d1','ref<read,LifetimeDomain>'),('d2','ref<read,LifetimeDomain>'),('a1','ptr<Page>'),('a3','ptr<Page>'),('a4','ptr<Page>')]; D=re.sub(r'loan_read\((d\d)\) \{ \|s\|',r'{ let s = \1;',A)
        if act=='twice': return None
        t+=f'fn pick(c: bool, {", ".join(f"{a}: {b}" for a,b in P)}) -> unit {{ if (c) {{ {D} }} else {{ unit }} }}\n'; c=str(live).lower()
        B=f'loan_read(d1) {{ |p| loan_read(d2) {{ |r| pick({c}, p, r, a1, a3, a4) }} }};' if act in OWN else f'loan_read(t) {{ |r| pick({c}, n, big, nil, r) }};'
    if why[:3]=='opt':
        if act not in('stale','deep','dom','right'): return None
        p,d,h={'stale':('a1','d1','let q = look(d, z); unit'),'deep':('a1','d1','let q = look2(d, z); unit'),'dom':('a3','d2','let q = look(d, z); unit'),'right':('a4','d1','put(d, z); unit')}[act]
        t+=f'fn may(o: Option<ptr<Page>>, d: ref<read,LifetimeDomain>) -> unit {{ match o {{ None => {{ unit }}, Some(z) => {{ {h} }}, }} }}\nfn none(d: ref<read,LifetimeDomain>) -> unit {{ may(Option<ptr<Page>>::None, d) }}\nfn some(d: ref<read,LifetimeDomain>, a: ptr<Page>) -> unit {{ may(Option<ptr<Page>>::Some(a), d) }}\n'
        B=f'loan_read({d}) {{ |s| '+(f'some(s, {p})' if live and why=='opt2' else 'none(s)' if why=='opt2' else f'may(Option<ptr<Page>>::{f"Some({p})" if live else "None"}, s)')+' };'
    t+='fn main() -> unit {\n'
    t+='    let n = usize(3); let big = usize(18446744073709551615); let nil = usize(0); let t = Array<u8,4>{ u8(1), u8(2), u8(3), u8(4) };\n'
    if act in OWN:
        get=lambda i,u:f'    let g{i} = match try_allocate_one<Page>() {{ None => {{ {u}return unit; }}, Some(x) => {{ x }}, }}; let OneBacking {{ allocation: m{i}, raw: w{i} }} = g{i}; let d{i} = lifetime_domain(); let s{i} = into_slot<Page>(w{i}); let a{i} = loan_read(d{i}) {{ |s| initialize(s{i}, Page {{ no: u8({i}) }}, s) }};\n'
        end=lambda a,i:f'let z{i} = loan_exclusive_read(d{i}) {{ |x| destroy({a}, x) }}; deallocate(m{i}, erase_slot<Page>(z{i})); finalize_domain(d{i}); '
        t+=get(1,'')+get(2,end('a1',1))+'    let y = loan_exclusive_read(d1) { |x| destroy(a1, x) }; let a3 = loan_read(d1) { |s| initialize(y, Page { no: u8(6) }, s) };\n    let a4 = loan_read(d1) { |s| let r = ref_from_ptr(read, a3, s); ptr_from_ref(r) };\n'
    t+='    '+B+'\n'
    if act in OWN: t+='    '+end('a3',1)+'\n    '+end('a2',2)+'\n'
    return t+'    unit\n}\n'
def every():
    for act,why,runs in itertools.product(ACT,('flag','less','none','field','loop','param','opt','opt2'),('dead','live')):
        s=make(act,why,runs)
        if s: yield (act,why,runs),s
def one(z):
    x,s=z; out=[]
    with tempfile.TemporaryDirectory() as D:
        f=D+'/a.nl'; open(f,'w').write(s)
        for N in V:
            p=subprocess.run([N,'--check',f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); ran=''
            if p.returncode==0:
                q=subprocess.run([N,'--emit-c17-to',D+'/a.c',f],capture_output=True,text=True)
                if q.returncode: ran='NO C'
                else:
                    subprocess.run(['gcc','-std=c17','-O1','-w','-fsanitize=address,undefined',D+'/a.c','-o',D+'/a'],check=True); ran='ran' if subprocess.run([D+'/a'],capture_output=True).returncode==0 else 'RAN BADLY'
            r=subprocess.run([N,'--audit-summaries',f],capture_output=True,text=True); J=[json.loads(l) for l in r.stdout.split('\n') if l[:1]=='{']
            out.append(('ok' if p.returncode==0 else m[1] if m else str(p.returncode),ran,sum(bool(l.get('carried_lacks') or l.get('carried_changed')) for l in J),r.returncode==p.returncode))
    return x,out
if __name__=='__main__':
    A=sys.argv[1:]
    if '--write' in A: i=A.index('--write'); d=pathlib.Path(A[i+1]); d.mkdir(parents=True,exist_ok=True); [(d/('.'.join(x)+'.nl')).write_text(s) for x,s in every()]; sys.exit()
    V=[os.path.abspath(a) for a in A]; R=[*ThreadPoolExecutor(4).map(one,every())]; C=collections.Counter
    for k,N in enumerate(V):
        g=lambda a,b:[(x,o[k]) for x,o in R if (x[0]=='no')==a and x[2]==b]; W=g(False,'live'); D=g(False,'dead'); G=g(True,'live')+g(True,'dead')
        print(os.path.basename(N),'| right, nothing wrong:',sum(o[0]=='ok' for x,o in G),'of',len(G),[(x,o[0]) for x,o in G if o[0]!='ok'],'| live and wrong, ACCEPTED:',[x for x,o in W if o[0]=='ok'],'of',len(W))
        print('   live refused with',C(o[0] for x,o in W).most_common()); print('   dead:',len(D),'accepted',sum(o[0]=='ok' for x,o in D),'by how the arm is chosen',sorted(C((x[1],o[0]=='ok') for x,o in D).items()),'refused with',C(o[0] for x,o in D if o[0]!='ok').most_common())
        print('   accepted and run:',C(o[1] for x,o in G+W+D if o[1]),'| audit: a line that says something was lacking',[x for x,o in G+W+D if o[2]],'| exit of the audit differs from --check',[x for x,o in G+W+D if not o[3]])
    if len(V)>1: print('differ between the two:',[(x,o[0][0],o[1][0]) for x,o in R if o[0][0]!=o[1][0]])
