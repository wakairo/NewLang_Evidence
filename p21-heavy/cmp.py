import sys,time,os,subprocess,resource
for f in sys.argv[1:]:
    o=[]
    for v in ('c0','nb'):
        t=time.time(); p=subprocess.Popen([f'./{v}/newlangc','--check',f],stdout=subprocess.PIPE,stderr=subprocess.STDOUT); d=p.stdout.read().decode().strip(); _,s,u=os.wait4(p.pid,0)
        o.append((s>>8,round(time.time()-t,2),u.ru_maxrss//1024,d[-0:150].replace('\n',' | ')))
    print(f,*[x[:3] for x in o],'SAME' if o[0][3]==o[1][3] and o[0][0]==o[1][0] else ('DIFF',o[0][3],o[1][3]))
