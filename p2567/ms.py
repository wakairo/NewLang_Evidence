import re,sys
t=open(sys.argv[1]).read().split('snapshot=')
thr=float(sys.argv[2])*1e6 if len(sys.argv)>2 else 15e6
for s in t:
    if 'heap_tree=peak' in s:
        for l in s.split('\n'):
            m=re.match(r'( *)n\d+: (\d+) (.*)',l)
            if m and len(m[1])<=4 and int(m[2])>thr: print(m[1],int(m[2])>>20,'MB',re.sub(r'0x\w+: ','',m[3])[:90])
