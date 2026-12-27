from defc import split
import difflib
for p in('web','book','twice'):
    s={m:split(open(f'lib/{m}/{p}.c','rb').read()) for m in('first','last','def')}
    for m in('last','def'):
        a,b=s['first'],s[m]; bad=[q for q in a[1] if a[1][q]!=b[1].get(q)]
        print(p,m,'functions',len(a[1]),'differ',len(bad),'head same',a[0]==b[0])
        for q in bad: print('  fn',q,[l for l in difflib.unified_diff(a[1][q].split('\n'),(b[1].get(q) or '').split('\n'),lineterm='',n=0)][2:8])
