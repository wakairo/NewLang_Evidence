import subprocess,re
cc=['/tmp/w/bin/gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic-errors','-O2','-fsanitize=address,undefined']
def go(n,t):
    open(f'/tmp/w/f/lx-{n}.nl','w').write(t); o=[]
    for c in('n0','n1'):
        r=subprocess.run([f'/tmp/w/{c}',f'/tmp/w/f/lx-{n}.nl'],capture_output=True,text=True); o.append(r.returncode or 'ok'); o+=re.findall(r'\[[A-Z0-9-]+\]',r.stderr)
    print(n,o)
N='Option<ptr<Node>>::'
for n,d,v in [('base','next:Option<ptr<Node>>,payload:u8','next:%s,payload:u8(2)'),('rev','payload:u8,next:Option<ptr<Node>>','payload:u8(2),next:%s'),('u16','next:Option<ptr<Node>>,payload:u16','next:%s,payload:u16(2)'),('two','next:Option<ptr<Node>>,p:Option<ptr<Node>>,payload:u8','next:%s,p:'+N+'None,payload:u8(2)')]:
    mk=lambda x:'Node{'+v%(N+x)+'}'
    pre=f'let tail={mk("None")};let p=loan_read(tail){{|r|ptr_from_ref(r)}};let head={mk("None")};'
    D='struct Node{'+d+'}'
    go(n+'-write',D+'fn main()->unit{'+pre+'let a=loan_write(head@next){|w|replace(w,'+N+'Some(p))};unit}')
    go(n+'-follow',D+'fn main()->unit{'+pre+'let a=loan_write(head@next){|w|replace(w,'+N+'Some(p))};let l=head@next;match l{None=>{unit},Some(q)=>{loan_read_ptr(q){|r|unit};unit}};unit}')
    go(n+'-init',D+'fn main()->unit{let tail='+mk('None')+';let p=loan_read(tail){|r|ptr_from_ref(r)};let head='+mk('Some(p)')+';unit}')
