import subprocess,re,os,time,sys
src=open('/tmp/w/flat.py').read().split("for name,g in S.items()")[0].replace('sys.argv[1]','0');ns={};exec(src,ns);D,A,H,C=ns['D'],ns['A'],ns['H'],ns['C']
def run(t,modes='012',env={}):
    f='/tmp/w/ret_%d.nl'%os.getpid();open(f,'w').write(t);o=[]
    for m in modes:
        t0=time.perf_counter();p=subprocess.run(['/tmp/w/nl',f],capture_output=True,text=True,env=dict(os.environ,NLPROTO=m,NLSTAT='1',**env));dt=time.perf_counter()-t0
        st=re.findall(r'STAT (.*)',p.stderr);o.append((p.returncode,(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',p.stderr) or ['ok'])[0],round(dt*1000),st[-1] if st else '',p))
    return o
if __name__=='__main__':
    STEP="fn step(on: bool, first: OneBacking, second: OneBacking, i: usize, j: usize) -> usize { let p = choose(on, first, second); "+D('p')+" if (on) { i } else { j } }\n"
    STEP2="fn step(on: bool, first: OneBacking, second: OneBacking, i: usize, j: usize) -> usize { if (on) { "+D('first')+D('second')+" i } else { "+D('second')+D('first')+" j } }\n"
    STEP3="fn step(on: bool, first: OneBacking, second: OneBacking, i: usize, j: usize) -> usize { let r = if (on) { "+D('second')+" (first, i) } }\n"
    def prog(n,step,use,flat=False):
        b=''
        for k in range(n):
            b+=A(f'x{k}','').replace('return unit','return u8(0)')+A(f'y{k}',D(f'x{k}')).replace('return unit','return u8(0)')+f"let f{k} = chance(); "
            if flat: b+=f"let p{k} = choose(f{k}, x{k}, y{k}); let r{k} = if (f{k}) {{ i }} else {{ j }}; {D(f'p{k}')}\n"
            else: b+=f"let r{k} = step(f{k}, x{k}, y{k}, i, j);\n"
        return H+C+step+"fn f(a: ref<read,Array<u8,6>>, i: usize, j: usize) -> u8 { let t = array_span(a); if (i < usize(6)) { "+b+use+" } else { u8(0) } }\nfn main() -> unit { let a = Array<u8,6>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6)}; let v = loan_read(a) { |r| f(r, usize(1), usize(9)) }; unit }\n"
    for nm,st,fl in(('step',STEP,0),('step2',STEP2,0),('flat',STEP,1)):
        for n in(1,2,3,4,8):
            print(nm,n,'BAD',[x[:4] for x in run(prog(n,st,f"read(element(t, r{n-1}))",fl))])
        print(nm,2,'GOOD',[x[:4] for x in run(prog(2,st,f"if (r1 < usize(6)) {{ read(element(t, r1)) }} else {{ u8(0) }}",fl))])
