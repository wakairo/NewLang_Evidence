import subprocess,os
s=open(subprocess.run("find /tmp/w/hist -name own-v5-probe-true.nl|head -1",shell=True,capture_output=True,text=True).stdout.strip()).read()
T={
'helper: p && probe()':s,
'helper: probe()':s.replace('p && probe()','probe()'),
'helper: probe() && p':s.replace('p && probe()','probe() && p'),
'helper: let q = probe(); p && q':s.replace('if (p && probe())','let q = probe(); if (p && q)'),
'main passes probe()':s.replace('p && probe()','p').replace('f(a, b, true)','f(a, b, probe())'),
'inline main: p && probe()':s[:s.index('fn f(')]+'fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let p = true; let k = if (p && probe()) { let x = close_letter(b); a } else { let x = close_letter(a); b }; let n = close_letter(k); assert(n <= u8(6)) }\n',
}
os.makedirs('/tmp/w/shape',exist_ok=True)
for i,(n,x) in enumerate(T.items()):
    f=f'/tmp/w/shape/p{i}.nl'; open(f,'w').write('// '+n+'\n'+x)
    print(n,[subprocess.run([f'/tmp/w/b-{b}/newlangc',*a,f],capture_output=True).returncode for b in('old','new') for a in(['--check'],['--emit-c17-to','/tmp/w/run/p.c'])])
