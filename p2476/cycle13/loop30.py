from conv import *
t=open('one30.nl').read();i=t.index(' match try_allocate_one<Link>');j=t.index(' let original=Sample')
print('whole',ch(t,'./nl')[1][:24]);print('no allocation',ch(t[:i]+t[j:],'./nl')[1][:24]);k=t.index(' let finish=loop');l=t.index(' let final=')
print('no loop',ch(t[:k]+' let finish=start;\n'+t[l:],'./nl')[1][:24])
b=t.index('   let old=loan_write');e=t.index('   continue(phase')
print('loop without the write',ch(t[:b]+t[e:],'./nl')[1][:24])
f=t[j:t.rindex('unit\n}')]
u=t[:t.index('fn main')]+'fn rest()->unit {\n'+f+' unit\n}\n'+'fn main()->unit {\n'+t[i:j]+' rest()\n}\n'
print('loop in its own function',ch(u,'./nl')[1][:24])
