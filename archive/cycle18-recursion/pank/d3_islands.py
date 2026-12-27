def cases(r):
    for k in range(60):
        w=r.randrange(1,9); h=r.randrange(0,8); b=[r.choice([48,48,49,49,49]) for _ in range(w*h)]; g=list(b); n=0
        for s in range(w*h):
            if g[s]!=49: continue
            n+=1; st=[s]; g[s]=48
            while st:
                i=st.pop(); x,y=i%w,i//w
                for X,Y in((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if 0<=X<w and 0<=Y<h and g[Y*w+X]==49: g[Y*w+X]=48; st.append(Y*w+X)
        yield 'islands',[('out','u8',b),w],n,[g]
