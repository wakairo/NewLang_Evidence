import subprocess,sys
W='loan_read({r}) {{ |s| storage_write_byte(s, usize(0), byte(u8(1))); unit }}; '
RD='loan_read({r}) {{ |s| let v = storage_read_byte(s, usize(0)); let x = u8(v); unit }}; '
S='struct Counter { amount: u32 }\n'
def main(pre,call,r): return S+pre+'fn work(c: bool) -> unit { match try_allocate_one<Counter>() { None => { unit }, Some(grant) => { '+call+RD.format(r=r)+f'deallocate({r[:-3] or "m"}allocation, {r}); unit }}, }} }}\nexport(c) fn go(c: bool) -> usize {{ work(c); usize(0) }}\nfn main() -> unit {{ unit }}\n'
P={}
for nm,b in (('ret first','if (c) {{ return {R}; }} else {{ unit }}; {W}{R}'),('write ret','if (c) {{ {W}return {R}; }} else {{ unit }}; {R}'),('arms','if (c) {{ unit }} else {{ {W}unit }}; {R}'),('always','{W}{R}')):
    w=W.format(r='raw')
    P['storage/'+nm]=main('fn g(raw: Storage, c: bool) -> Storage { '+b.format(R='raw',W=w)+' }\n','let OneBacking { allocation, raw } = grant; let raw2 = g(raw, c); ','raw2').replace('deallocate(allocation,','deallocate(allocation,').replace('raw2allocation','allocation')
    P['one/'+nm]=main('fn g(o: OneBacking, c: bool) -> OneBacking { let OneBacking { allocation, raw } = o; '+b.format(R='OneBacking { allocation: allocation, raw: raw }',W=w)+' }\n','let OneBacking { allocation, raw } = g(grant, c); ','raw')
for k,t in P.items():
    t=t.replace('deallocate(rallocation','deallocate(allocation').replace('deallocate(allocation','deallocate(allocation').replace('deallocate(mallocation','deallocate(allocation')
    for b in sys.argv[1:]:
        q=subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True); print(k,b[-3:],q.returncode,q.stderr[:200].strip())
