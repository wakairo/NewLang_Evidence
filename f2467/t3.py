from lib import *
exec(open('t1.py').read().split('C={}')[0].split('import *')[1])
src=open('t2.py').read()
L="loan_read(life) { |s| link(a, Option<ptr<Node>>::Some(%s), s) }"
FOL="let m = loan_read(life) { |s| next(%s, s) };\nlet v = match m { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };\n"
C={}
fns=src.split('fns="""')[1].split('"""')[0]
for total in range(30,66):
  b="ten();\n"*(total//10)+"nop();\n"*(total%10)
  for tag,use in (('ins',"loan_read(life) { |s| ins(pick, a, b, s) };\n"),):
    C[f'mark{total}-{tag}']=prog(fns,b+"odd(Option<u8>::None);\n"+use+end('b')+FOL%'a'+end('a')+"finalize_domain(life)\n")
import lib
with cf.ThreadPoolExecutor(4) as ex:
  for n,o in ex.map(lambda c: one(*c,limit=1),C.items()): print(n,o['check'],o['d'][:60],o.get('native'),o.get('ASAN'))
