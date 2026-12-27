import re,sys
# rmfn.py FILE name...: delete definitions and prototypes with the comment right above
f=sys.argv[1];s=open(f).read()
for name in sys.argv[2:]:
    n=0
    while True:
        m=re.search(r'^(?=[A-Za-z])(?:[^\n;{}()#/]*\n)?[^\n;{}()#]*\b'+name+r'\(',s,re.M)
        if not m:break
        i=m.end();d=1
        while d:
            d+={'(':1,')':-1}.get(s[i],0);i+=1
        while s[i] in ' \n':i+=1
        if s[i]==';':i+=1
        else:
            assert s[i]=='{',(name,s[i-50:i+20]);d=1;i+=1
            while d:
                d+={'{':1,'}':-1}.get(s[i],0);i+=1
        a=m.start()
        c=s.rfind('/*',0,a)
        if c>=0 and re.fullmatch(r'/\*(?:(?!\*/).)*\*/\n',s[c:a],re.S):a=c
        while s[i:i+1]=='\n' and s[a-1:a]=='\n' and s[i+1:i+2]=='\n':i+=1
        s=s[:a]+s[i:].lstrip('\n') if s[a-2:a]=='\n\n' else s[:a]+s[i+1:]
        n+=1
    print(name,n)
open(f,'w').write(s)
