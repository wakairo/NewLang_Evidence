M=2**64
def run(L,m):
    i1,c2=m,L; hits=0; steps=0
    while i1<L:
        i4,c5=0,c2; 
        while i4<m:
            i8,c9=c2,i1
            while i8<m: i8,c9=i8+1,i8; steps+=1
            r7=c9
            if i1>=r7: break
            hits+=1; i4+=1; c5+=1
            if steps>10**5: return hits
        i1+=1; c2//=2
    return hits
t=n=0
for L in range(0,90):
    for m in range(0,95): n+=1; t+=run(L,m)
print(n,'inputs, reached',t)
