import datetime
def cases(r):
    def d(y,m,x):
        try: return datetime.date(y,m,x)
        except (ValueError,OverflowError): return None
    pick=[(1,1,1),(9999,12,31),(1970,1,1),(2000,2,29),(1900,2,29),(2024,2,29),(2023,2,29),(0,1,1),(2020,13,1),(2020,0,1),(2020,4,31),(-5,3,3),(10000,1,1),(2020,1,0),(2020,1,-2147483648)]
    pick+=[(r.randint(1,9999),r.randint(1,12),r.randint(1,31)) for _ in range(120)]
    for y,m,x in pick:
        t=d(y,m,x); e=datetime.date(1970,1,1)
        yield 'number_of',[y,m,x,('ref','i32',55)],(t-e).days if t else -2147483648,[[t.weekday() if t else 55]]
        n=r.choice([0,1,5,40,370])
        if t:
            u=min(t.toordinal()+n,datetime.date.max.toordinal()); u=datetime.date.fromordinal(u)
            yield 'after',[('ref','i32',y),('ref','i32',m),('ref','i32',x),n],True,[[u.year],[u.month],[u.day]]
        else: yield 'after',[('ref','i32',y),('ref','i32',m),('ref','i32',x),n],False,[[y],[m],[x]]
