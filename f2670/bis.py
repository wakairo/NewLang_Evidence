import subprocess,sys
p=sys.argv[1]; A=open('/tmp/b/all').read().split(); ix=lambda s:next(i for i,x in enumerate(A) if x.startswith(s))
lo,hi=ix(sys.argv[2]),ix(sys.argv[3])   # lo は新しい側（受理）、hi は古い側（断る）
def acc(i):
    o=subprocess.run(['/tmp/b/at.sh',A[i]],capture_output=True,text=True).stdout; print(p,o.strip(),flush=True); return f' {p}=0' in o
if p=='order':
    for s in('50a98a85','32733c6c','2ab519dc','cafbdc70','3205cd0e'):
        if not acc(ix(s)): hi=ix(s); break
        lo=ix(s)
while hi-lo>1:
    m=(lo+hi)//2
    if acc(m): lo=m
    else: hi=m
print('==',p,'最初に受理',A[lo],'その前',A[hi])
