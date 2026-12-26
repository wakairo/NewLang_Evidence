"""A C type of unknown size is compared as the 1 byte at its address.
Brute force: the check never stops a call whose true ranges are disjoint; it finds
every pair with the same address, and misses only what the promise must cover."""
from itertools import product
stop=miss=0; false=0
for a,la,b,lb,known in product(range(9),range(1,5),range(9),range(0,5),(0,1)):
    if not known and lb==0: continue           # an unknown C object has at least 1 byte
    true = lb>0 and a<b+lb and b<a+la
    lb1 = lb if known else 1
    chk = lb1>0 and a<b+lb1 and b<a+1
    if chk and not true: false+=1
    if chk: stop+=1
    if true and not chk: miss+=1
    if not known and a==b: assert chk
print("stopped",stop,"stopped although disjoint",false,"overlaps left to the promise",miss)
