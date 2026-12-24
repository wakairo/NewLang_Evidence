"""Source-level emulation of world splitting on the UNMODIFIED compiler.
Each `if (COND) {A} else {B}` with a run-time condition is specialised to A or B
(all 2^n choices), and also expanded by tail duplication into one program."""
import re,sys,itertools,subprocess,tempfile,os
N=os.environ.get('N','/home/user/w/base/build/newlangc')
def block(s,i):
    d=0
    for j in range(i,len(s)):
        if s[j]=='{': d+=1
        elif s[j]=='}':
            d-=1
            if d==0: return j+1
def find_ifs(s):
    out=[]
    for m in re.finditer(r'if \((c0|c|on|m|c1|c2|c3)\) (?=\{)',s):
        a=m.end(); b=block(s,a); assert s[b:b+6]==' else ',s[b:b+20]
        e=block(s,b+6); out.append((m.start(),m.group(1),s[a:b],s[b+6:e],e))
    return out
def specialise(s,bits):
    for (st,_,A,B,e),bit in reversed(list(zip(find_ifs(s),bits))):
        s=s[:st]+(A if bit else B)+s[e:]
    return s
def taildup(s):
    """if inside a statement sequence: `PRE if(c){A}else{B} REST }` -> `PRE if (c) { A REST } else { B REST } }`"""
    ifs=find_ifs(s)
    if len(ifs)!=1: return None
    st,c,A,B,e=ifs[0]
    # enclosing block of the statement and the start of the statement
    d=0;j=st
    while True:
        j-=1
        if s[j]=='}': d+=1
        elif s[j]=='{':
            if d==0: break
            d-=1
        elif s[j]==';' and d==0: break
    start=j+1; m=re.match(r'\s*\|\w+\|',s[start:]); start+=m.end() if m else 0; d=0;k=e
    while True:
        if s[k]=='{': d+=1
        elif s[k]=='}':
            if d==0: break
            d-=1
        k+=1
    pre=s[start:st]; rest=s[e:k]
    return s[:start]+f' if ({c}) {{ {pre}{A}{rest} }} else {{ {pre}{B}{rest} }} '+s[k:]
def run(src,native=True):
    with tempfile.TemporaryDirectory() as d:
        p=d+'/a.nl'; open(p,'w').write(src)
        r=subprocess.run([N,'--check',p],capture_output=True,text=True)
        if r.returncode:
            m=re.search(r'(\d+:\d+)[^\n]*?error\((\w+)\)\[([^\]]+)\]',r.stderr); return ' '.join(m.groups()) if m else r.stderr[:200]
        if not native: return 'CHECK ok'
        r=subprocess.run([N,p],capture_output=True,text=True)
        if r.returncode: return 'C17 '+r.stderr[:120]
        open(d+'/a.c','w').write(r.stdout)
        g=subprocess.run(['gcc-14','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover',d+'/a.c','-o',d+'/x'],capture_output=True,text=True)
        if g.returncode: return 'GCC '+g.stderr[:200]
        return f"native {subprocess.run([d+'/x'],capture_output=True).returncode}"
if __name__=='__main__':
    for f in sys.argv[1:]:
        s=open(f).read(); n=len(find_ifs(s))
        print('==',os.path.basename(f),'ifs',n,'| original:',run(s))
        for b in itertools.product([1,0],repeat=n): print('   world',b,run(specialise(s,b)))
        t=taildup(s)
        if t: print('   tail-duplicated:',run(t))
