import sys
exec(open('/tmp/lim.py').read().split("if __name__")[0])
for k in (1,2,3,4,5): show(f'w{k}',prog(2,worlds(k)));show(f'w{k}_BAD',prog(2,worlds(k),early=1))
for k in (1,2,3,4,5): 
    f,b=edges(k); show(f'e{k}',prog(2,b,f)); show(f'e{k}_BAD',prog(2,b,f,early=1))
for k in (2,3,4): show(f'a{k}',prog(k,alts(k))); show(f'a{k}_BAD',prog(k,alts(k),early=k-1))
