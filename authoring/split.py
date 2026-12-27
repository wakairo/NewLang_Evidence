import sys,re,pathlib
src,out=sys.argv[1:3]
o=pathlib.Path(out); o.mkdir(parents=True,exist_ok=True)
parts=re.split(r'^=== (\w+)\n',pathlib.Path(src).read_text(),flags=re.M)
for i in range(1,len(parts),2): (o/(parts[i]+'.nl')).write_text(parts[i+1])
print((len(parts)-1)//2)
