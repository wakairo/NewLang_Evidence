from lib import *
exec(open('t3.py').read().split("for total")[0].replace("from lib import *",""))
C={}
for total in (57,58,59,60):
  b="ten();\n"*(total//10)+"nop();\n"*(total%10)
  C[f'bad{total}']=prog(fns,b+"odd(Option<u8>::None);\nloan_read(life) { |s| ins(pick, a, b, s) };\n"+end('b')+FOL%'a'+"assert(v == u32(0));\n"+end('a')+"finalize_domain(life)\n")
go(C)
open('bad58.nl','w').write(C['bad58'])
