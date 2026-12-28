import re,sys
s=open(sys.argv[1]).read()
s=re.sub(r'[ \t]*/\*@.*?\*/','',s,flags=re.S); s=re.sub(r'[ \t]*//@.*','',s); s=re.sub(r'/\* For the proofs:.*?\*/\n','',s,flags=re.S)
s=re.sub(r'\n[ \t]*(?=\n[ \t]*\n)','',s); s=re.sub(r'\n{3,}','\n\n',s); open(sys.argv[2],'w').write(s)
