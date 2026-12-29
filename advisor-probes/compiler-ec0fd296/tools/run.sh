#!/bin/bash
# file -> name old/new rc sec MB diag
f=$1
for v in old new; do
/usr/bin/env python3 -I - "$v" "$f" <<'P'
import sys,subprocess,resource,time,re
v,f=sys.argv[1:]
t=time.time()
try:
  p=subprocess.run([f'/home/user/{v}/b/newlangc','--check',f],capture_output=True,text=True,timeout=60); rc=p.returncode; o=p.stderr+p.stdout
except subprocess.TimeoutExpired: rc='TO'; o=''
m=re.search(r'\[?([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)',o)
print(v,f.split('/',1)[-1],rc,round(time.time()-t,2),resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss//1024,m and m.group(1),sep='\t')
P
done
