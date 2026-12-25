import subprocess,re,sys
# 使い方：python3 -I select.py git.git （2026-05-01以降を bare で clone したもの）
r=sys.argv[1]
o=subprocess.run(['git','-C',r,'log','--no-merges','--since=2026-05-19','--name-only','--format=%x01%h%x02%cs%x02%s%x02%b%x03'],capture_output=True).stdout.decode('utf8','replace')
SEC=re.compile(r'cve-|security|vulnerab|ghsa|attack|malicious|exploit|fuzz|untrusted|crafted|hostile',re.I)
BUG=re.compile(r'\b(leak|crash|segfault|off[- ]by[- ]one|use[- ]after|double[- ]free|uninitiali[sz]ed|out[- ]of[- ]bounds|overrun|underflow|overflow|wrong|incorrect|null pointer|dangling|fix(es)?|regression|truncat)',re.I)
n=[0]*5;out=[]
for c in o.split('\x01')[1:]:
    head,files=c.rsplit('\x03',1);h,d,s,b=head.split('\x02',3)
    n[0]+=1
    if not BUG.search(s+' '+b): continue
    n[1]+=1
    if SEC.search(s+' '+b): continue
    n[2]+=1
    f=files.split();cs=[x for x in f if x.endswith('.c') and not re.match(r'(t|tests?)/',x) and '/tests/' not in x];ts=[x for x in f if re.match(r'(t|tests?)/',x) or '/tests/' in x]
    if not cs or len(cs)>3: continue
    n[3]+=1
    if not ts: continue
    n[4]+=1;out.append((h,d,s,cs))
print(r,dict(zip(['all','bugword','nonsec','c<=3','+test'],n)),file=sys.stderr)
for h,d,s,cs in out: print(r[:-4],h,d,s[:85],','.join(cs)[:60],sep='|')
