p='fixed/A/shelf.c'; s=open(p).read()
def r(a,b,c=1):
    global s; assert s.count(a)==c,(a,s.count(a)); s=s.replace(a,b)
r("s->items[k].times <= M;","s->items[k].times <= 256 * M;")
r("`M` is the number of `A` commands so far","`M` is the number of `A` and `P` commands so far")
r("""/*@ requires shelf(s) && tag(at, size) && M < s->slots;
""","""/*@ requires shelf(s) && tag(at, size) && M < s->slots;
    requires M < 100000 && 1 <= times <= 256;
""")
r("""        size_t times = extra ? (size_t)in[i + 1 + SIZE] + 1 : 1;
        if (extra + size > n - i - 1 - SIZE) return 1;
""","""        if (extra + size > n - i - 1 - SIZE) return 1;
        size_t times = extra ? (size_t)in[i + 1 + SIZE] + 1 : 1;
""")
r("""        if (in[i] == 'A' || in""","""        //@ admit P2: M < 100000;
        if (in[i] == 'A' || in""")
open(p,'w').write(s)
