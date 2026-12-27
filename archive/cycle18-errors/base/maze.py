def cases(r):
    for k in range(60):
        w,h=r.randint(1,7),r.randint(1,7); m=[r.choice('##..... '[:r.choice([4,8])]) for _ in range(w*h)]
        if r.random()<.95: m[r.randrange(w*h)]='S'
        if r.random()<.95: m[r.randrange(w*h)]='E'
        H=h+(r.random()<.05)
        if 'S' not in m or 'E' not in m or H!=h: want=-2
        else:
            d={m.index('S'):0}; q=[m.index('S')]
            for c in q:
                x,y=c%w,c//w
                for a,b in((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if 0<=a<w and 0<=b<h and m[b*w+a]!='#' and b*w+a not in d: d[b*w+a]=d[c]+1; q.append(b*w+a)
            want=d.get(m.index('E'),-1)
        yield 'shortest_way',[('in','u8',[ord(c) for c in m]),w,H],want,[]
