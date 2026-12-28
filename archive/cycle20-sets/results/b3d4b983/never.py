import sys,subprocess,re
sys.path.insert(0,'/home/user/NewLang_Evidence/archive/cycle19-scale'); import mix
for l in open('/tmp/t20/same-u1.tsv'):
    g,n,d=l.split('\t')[:3]
    if d=='same' or g!='mix': continue
    p=f'/tmp/t20/C/{g}/{n}.nl'; N=[{x for x in subprocess.run(['/tmp/s19/'+b,'--check',p],capture_output=True,text=True).stderr.split('\n') if 'UNENTERED' in x} for b in('m11','u1')]
    for x in N[0]-N[1]:
        m=re.search(r'nl:(\d+):(\d+)-\d+:(\d+)',x); L=open(p).read().split('\n'); s=L[int(m[1])-1]; i=int(m[3])-1; j=s.index('else { ',i)
        L[int(m[1])-1]=s[:j]+'else { assert(usize(1) == usize(2)); '+s[j+7:]; t='\n'.join(L); print(n,x[-70:],'| as written:',mix.oracle(open(p).read())[0],'| with a trap where it says never:',mix.oracle(t)[0], '| trap everywhere first (control):',mix.oracle(t.replace('usize(1) == usize(2)','usize(1) == usize(1)'))[0])
