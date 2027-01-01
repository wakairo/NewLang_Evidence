"""sharedloop.py CAND FROM N: loops and trees over whole owners { ptr, Allocation } under one Domain outside, in a function or not.
The same text with an owner that is a number gives the right answer (--check, C and values, with allocation failures); wrong ones (left, twice, stale, other Domain) must be refused."""
import sys,re,random,subprocess,tempfile,os
sys.path.insert(0,'/home/user/cand/tests/p2657'); import loops as L, edges as E
K,S,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
SIDE='sum Side { Left, Right, }\nfn side(c: bool) -> Side { if (c) { Side::Left } else { Side::Right } }\nfn main() -> unit { unit }\n'
P={'ptr':'struct Page { no: u8 }\nstruct Keep { at: ptr<Page>, mem: Allocation }\nstruct Full { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }\n'+SIDE,'number':'struct Page { no: u8 }\nstruct Keep { no: u8 }\n'+SIDE}
END={'ptr':'{ let Keep { at, mem } = %s; let n8 = loan_read(LIFE) { |s| let r = ref_from_ptr(read, at, s); read(r@no) }; let g8 = loan_exclusive_read(LIFE) { |w| destroy(at, w) }; deallocate(mem, erase_slot<Page>(g8)); n8 }','number':'%s@no'}
class G(L.Loop):
    def __init__(s,seed,kind,wrong=None):
        super().__init__(seed,kind,wrong); s.whole=[True]*s.random.choice((1,2,2)); s.loop=s.random.random()<.7
    def change(s,how,x,v):
        if s.kind=='number': return f'Keep {{ no: {x+"@no" if how=="parts" else f"u8({v})"} }}'
        o=f'let Keep {{ at, mem }} = {x}; '
        if how=='parts': return '{ '+o+'Keep { at: at, mem: mem } }'
        if how=='write': return '{ '+o+f'loan_read(LIFE) {{ |s| let w = ref_from_ptr(write, at, s); store(w@no, u8({v})) }}; Keep {{ at: at, mem: mem }} }}'
        life='LIFE'
        if s.wrong=='other': s.wrong=None; life='OTHER'
        t='{ '+o+'let g8 = loan_exclusive_read(LIFE) { |w| destroy(at, w) }; '
        if s.wrong=='stale': s.wrong=None; return t+f'let n8 = loan_read(LIFE) {{ |s| initialize(g8, Page {{ no: u8({v}) }}, s) }}; let z8 = loan_read(LIFE) {{ |s| let r = ref_from_ptr(read, at, s); read(r@no) }}; Keep {{ at: n8, mem: mem }} }}'
        return t+f'let n8 = loan_read({life}) {{ |s| initialize(g8, Page {{ no: u8({v}) }}, s) }}; Keep {{ at: n8, mem: mem }} }}'
    def leaf(s,own,again):
        r=s.random; own=dict(own); w=s.wrong; t='';given=[]
        for _ in s.whole if again else [0]:
            x=r.choice(list(own)); del own[x]; 
            if r.random()<.6: y=s.name(); t+=f'let {y} = {s.change(r.choice(("parts","write","root")),x,r.randrange(20,90))}; '; x=y
            given.append(x)
        for x in own:
            if s.wrong=='left': s.wrong=None; continue
            t+=f'let e{x} = {END[s.kind]%x}; '
            if s.wrong=='twice': s.wrong=None; t+=f'let f{x} = {END[s.kind]%x}; '
        if again: return t+f'continue({", ".join(given)}, i + u8(1));'
        return t+(f'break {given[0]};' if s.loop else given[0])
    def node(s,own,d,again):
        r=s.random
        if d==0: return s.leaf(own,again and r.random()<.7)
        a,b=s.node(own,d-1,again),s.node(own,d-1,again); c=r.choice('cd')
        return r.choice((f'if ({c}) {{ {a} }} else {{ {b} }}',f'match side({c}) {{ Left => {{ {a} }}, Right => {{ {b} }}, }}',f'match try_allocate_one<Page>() {{ None => {{ {a} }}, Some(g7) => {{ let OneBacking {{ allocation, raw }} = g7; deallocate(allocation, raw); {b} }}, }}'))
    def source(s,number):
        r=s.random; n=len(s.whole); N2=['p','q'][:n]; own={x:True for x in N2}
        if s.loop:
            last=s.node(own,1,False); body=s.node(own,r.choice((1,2)),True)
            sel=f'loop ({", ".join(f"{x} = {y}" for x,y in zip(N2,"ab"))}, i = u8(0)) {{ if (i >= u8(3)) {{ {last} }} else {{ unit }}; {body} }}'
        else: sel=s.node({x:True for x in 'ab'[:n]},r.choice((1,2,2)),False)
        use=f'let k = {sel}; let v = {END[s.kind]%"k"}; '
        if r.random()<.3: use=f'let k0 = {sel}; let k = {s.change("root","k0",77)}; let v = {END[s.kind]%"k"}; '
        ptr=s.kind=='ptr'; fn=r.random()<.5; fin='finalize_domain(LIFE); ' if ptr else ''; text=''
        if fn and os.environ.get('PARTS') and 'OTHER' not in use:
            whole=r.random()<.5; part=True
            if ptr:
                form=", ".join((f"{x}: Keep" if whole else f"at{x}: ptr<Page>, mem{x}: Allocation") for x in "ab"[:n])+", life: LifetimeDomain"
                pre='' if whole else ''.join(f'let {x} = Keep {{ at: at{x}, mem: mem{x} }}; ' for x in "ab"[:n])
                out='{ let Keep { at, mem } = %s; Full { at: at, mem: mem, life: life } }' if part else 'Pack { k: %s, life: life }'
                un='' if whole else ''.join(f'let Keep {{ at: at{x}, mem: mem{x} }} = {x}; ' for x in "ab"[:n])
                act=", ".join(x if whole else f"at{x}, mem{x}" for x in "ab"[:n])+", life"
                back='let Full { at, mem, life: back } = ' if part else 'let Pack { k, life: back } = '
                post='let k = Keep { at: at, mem: mem }; ' if part else ''
                text=f'fn f{number}({form}, c: bool, d: bool) -> {"Full" if part else "Pack"} {{ {pre}let k = {sel}; {out%"k"} }}\n'
                use='{ '+un+back+f'f{number}({act}, c, d); '+post+f'let v = {END["ptr"]%"k"}; '.replace('LIFE','back')+'finalize_domain(back); v }'
            else:
                text=f'fn f{number}({", ".join(f"{x}: Keep" for x in "ab"[:n])}, c: bool, d: bool) -> Keep {{ {sel} }}\n'
                use=f'{{ let k = f{number}({", ".join("ab"[:n])}, c, d); let v = {END["number"]%"k"}; v }}'
        elif fn:
            oth='OTHER' in use
            text=f'fn f{number}({", ".join(f"{x}: Keep" for x in "ab"[:n])}{", life: LifetimeDomain" if ptr else ""}{", other: LifetimeDomain" if oth else ""}, c: bool, d: bool) -> u8 {{ {use}{fin}{"finalize_domain(OTHER); " if oth else ""}v }}\n'
            use=f'f{number}({", ".join("ab"[:n])}{", life" if ptr else ""}{", other" if oth else ""}, c, d)'
        else:
            use=use+fin+('finalize_domain(other); ' if 'OTHER' in use else '')+'v'
        def mk(x,v,none,rest):
            init=f'let OneBacking {{ allocation: m{x}, raw: r{x} }} = g{x}; '+(f'let t{x} = into_slot<Page>(r{x}); let p{x} = loan_read(LIFE) {{ |s| initialize(t{x}, Page {{ no: u8({v}) }}, s) }}; let {x} = Keep {{ at: p{x}, mem: m{x} }}; ' if ptr else f'deallocate(m{x}, r{x}); let {x} = Keep {{ no: u8({v}) }}; ')
            return f'match try_allocate_one<Page>() {{ None => {{ {none} }}, Some(g{x}) => {{ {init}{rest} }}, }}'
        other='finalize_domain(other); ' if 'OTHER' in use or ', other' in use else ''
        rest=use
        if n==2: rest=mk('b',3,f'let z = {END[s.kind]%"a"}; {fin}{other}z',rest)
        rest=mk('a',2,f'{fin}{other}u8(0)',rest)
        head='let life = lifetime_domain(); ' if ptr else ''
        if other: head+='let other = lifetime_domain(); '
        text+=f'export(c) fn go{number}(c: bool, d: bool) -> u8 {{ {head}{rest} }}\n'
        return text.replace('LIFE','life').replace('OTHER','other')
def main():
    from pathlib import Path
    good=bad=0; why={}
    with tempfile.TemporaryDirectory() as D:
        D=Path(D); f=D/'x.nl'; ok=[]
        def ask(t):
            f.write_text(t); return [subprocess.run([K,*m,f],capture_output=True,text=True) for m in(['--check'],['--emit-c-library',D/'x'])]
        for i in range(S,S+N):
            n=ask(P['number']+G(i,'number').source(i)); p=ask(P['ptr']+G(i,'ptr').source(i))
            if n[0].returncode: print('control',i,n[0].stderr[:150]); continue
            if p[0].returncode or p[1].returncode: print('REFUSED',i,p[0].returncode,p[1].returncode,p[1].stderr[-200:]); continue
            ok.append(i)
            g=G(i,'ptr',('left','twice','stale','other')[i%4]); t=g.source(i)
            if g.wrong or t==G(i,'ptr').source(i): continue
            b=ask(P['ptr']+t); c=(b[0].stderr.split('[')+[''])[1].split(']')[0]; why[c]=why.get(c,0)+1; bad+=1
            if b[0].returncode!=3 or b[1].returncode!=3: print('WRONG ACCEPTED',i,b); open('/tmp/wa.nl','w').write(P['ptr']+t)
        for j in range(0,len(ok),40):
            o=ok[j:j+40]; r=[E.run(K,'gcc-14',['-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all'],D,P[k],{i:G(i,k).source(i) for i in o}) for k in('number','ptr')]
            for i in o:
                if r[0][str(i)]!=r[1][str(i)]: print('VALUES',i,r[0][str(i)],r[1][str(i)])
            good+=len(o)
    print('good',good,'bad',bad,why)
main()
