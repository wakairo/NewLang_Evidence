"""Which small shape does CHECK accept and C17 refuse?"""
import subprocess,sys,re,os
B=sys.argv[1]
S='struct S { a: u8, b: u8 }\n'
def al(x):return 'match try_allocate_one<u8>() { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); unit }, };\n'+x
W='let o = S { a: u8(1), b: u8(2) };\n'
def L(body):return 'let r = loop (p = usize(0)) { if (p < usize(4)) { %s continue(p + usize(1)); } else { break p; } };\n'%body
fw='loan_write(o@b) { |w| replace(w, u8(3)) };'
V={'struct field, no alloc':W+L(fw),
'struct field, alloc before':W+al(L(fw)),
'struct field, alloc after':W+L(fw)+al(''),
'whole struct, alloc':W+al(L('loan_write(o) { |w| replace(w, S { a: u8(5), b: u8(3) }) };')),
'scalar local, alloc':'let o = u8(1);\n'+al(L('loan_write(o) { |w| replace(w, u8(3)) };')),
'array element, alloc':'let o = [u8(1), u8(2)];\n'+al(L('loan_write(o[0]) { |w| replace(w, u8(3)) };')),
'read field in loop, alloc':W+al(L('let z = o@b;')),
'nested block write, no loop, alloc':W+al(fw),
'while-free loop no write, alloc':al(L('')),
'write depends on state, alloc':W+al(L('let v = o@a; loan_write(o@b) { |w| replace(w, v) };')),
}
def run(t,k):
    open('/tmp/s.nl','w').write(t);r=[]
    for m in('--check',''):
        q=subprocess.run([B,*filter(None,[m]),'/tmp/s.nl'],capture_output=True,text=True,env=dict(os.environ,NLSUP='30',NLROUTE='1'))
        e=re.search(r'(\d*):?\d*-?.*\w+\)\[([^]]+)\]: (.*)',q.stderr);r.append('ok' if not q.returncode else (e[2]+': '+e[3][:80] if e else q.stderr[:200]))
    print(k,r)
if __name__=='__main__':
    for k,v in V.items():run(S+'fn main() -> unit {\n'+v+'unit\n}\n',k)
    fnl=S+'fn go() -> unit {\n'+W+L(fw)+'unit }\nfn main() -> unit {\n'
    run(fnl+al('go()')+'}\n','loop in own function, alloc in main')
    run(fnl+'go()\n}\n','loop in own function, no alloc')
