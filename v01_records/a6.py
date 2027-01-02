"""Which refs to a fixed Array may be a parameter of an ordinary function (A6)."""
import sys,subprocess
for t in('u8','usize','bool','byte','m32','P','Array<u8,2>','Option<u8>','ptr<u8>','O'):
  for n in(0,4):
    for mode in('read','write'):
        s=f'struct P {{ a: u8, b: bool }}\nstruct O {{ a: Array<u8,2>, b: u8 }}\nfn f(r: ref<{mode},Array<{t},{n}>>) -> usize {{ len(array_span(r)) }}\n'
        if 'O' !=t: s=s.replace('struct O { a: Array<u8,2>, b: u8 }\n','')
        open('_.nl','w').write(s); r=subprocess.run([sys.argv[1],'--check','_.nl'],capture_output=True,text=True)
        print(t,n,mode,'accept' if r.returncode==0 else (r.stderr+r.stdout).split(']')[0].split('[')[-1],end='; ')
  print()
