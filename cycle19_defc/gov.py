from defc import *
os.environ['NL_C_GOVERNS']='1'
J=[x for s in('','T') for x in pickle.load(open(f'defc{s}.pkl','rb')) if x[2]]
J=[(x[0],{l[0]:l[2] for l in x[2][2][2] if l[1] in('refused','no-c')}) for x in J]; J=[j for j in J if j[1]]
def g(j): return j,r(j[0],'def')
if __name__=='__main__':
    with Pool(4) as P: R=P.map(g,J,8)
    C=collections.Counter(); pickle.dump(R,open('gov.pkl','wb'))
    for (f,b),(rc,c,n) in R:
        n={l[0]:l for l in n}
        for q in b: C[b[q],n[q][1] if q in n else 'none',n[q][2] if q in n else '']+=1
    for a in C.most_common(): print(a)
