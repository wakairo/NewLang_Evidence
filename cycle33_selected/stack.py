import sys,subprocess,time,resource
def gen(src,n,mode):
    head=src[:src.index('fn main()')]
    o=[head,'fn flag(s: u8) -> bool { let c = open_letter(s); match c { Vacant => { false }, Sealed(p) => { let z = close_letter(Cabinet::Sealed(p)); z == s }, } }\n','fn main() -> unit {\n']
    for i in range(n): o.append(f'let p{i} = flag(u8({i+1}));\n')
    if mode=='live': # all selections stay alive until the end
        for i in range(n):
            o.append(f'let a{i} = open_letter(u8({i+10})); let b{i} = open_letter(u8({i+50}));\nlet k{i} = if (p{i}) {{ let x = close_letter(b{i}); a{i} }} else {{ let y = close_letter(a{i}); b{i} }};\n')
        for i in range(n): o.append(f'let z{i} = close_letter(k{i});\n')
    else: # each selection picks from the one before
        o.append('let k = open_letter(u8(9));\n')
        for i in range(n):
            o.append(f'let b{i} = open_letter(u8({i+50}));\nlet k = if (p{i}) {{ let x = close_letter(b{i}); k }} else {{ let y = close_letter(k); b{i} }};\n'.replace('let k =',f'let k{i+1} =').replace('k }',f'K }}').replace('close_letter(k)',f'close_letter(K)').replace('K',f'k{i}'))
        o[-n-1]='let k0 = open_letter(u8(9));\n'
        o.append(f'let z = close_letter(k{n});\n')
    o.append('}\n'); return ''.join(o)
base='ev/advisor-probes/compiler-e1cfa160/runtime-choice-then-use/'
for c in sys.argv[1:]:
  for kind in ('own','heap'):
    src=open(base+kind+'/v1_copy_stmt_between.nl').read()
    for mode in ('live','chain'):
      for n in (1,2,4,6,8,12,16):
        f=f'stack/{kind}-{mode}-{n}.nl'; open(f,'w').write(gen(src,n,mode))
        r=[]
        for a in (['--check',f],['--emit-c17-to','stack/o.c',f]):
            t=time.time(); p=subprocess.run([c]+a,capture_output=True,text=True); dt=time.time()-t
            e=p.stderr.split('[')[1].split(']')[0] if '[' in p.stderr else ''
            r.append(f'{p.returncode} {dt:.2f}s {e}')
        print(c.split('/')[-2],kind,mode,n,*r,sep='\t',flush=True)
