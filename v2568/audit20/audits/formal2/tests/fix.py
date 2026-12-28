import shutil,sys
def fix(x, reps):
    s=open(x+'/shelf.c').read()
    for a,b in reps:
        assert s.count(a)==1,(x,a,s.count(a)); s=s.replace(a,b)
    open('fixed/%s/shelf.c'%x,'w').write(s)
S5='/*@ assert layout(s); */ /*@ assert heads(s); */ /*@ assert nexts(s); */ /*@ assert times(s); */ /*@ assert tags(s); */'
fix('B',[
("`M` is the number of `A` commands so far","`M` is the number of `A` and `R` commands so far"),
("""    ensures shelf(s) && M == \\old(M) + 1; */
static void add(""","""    ensures shelf(s) && M == \\old(M) + 1;
    ensures \\exists integer j; 0 <= j < s->count && \\result == s->items + j; */
static struct item *add("""),
(S5+"\n        return;",S5+"\n        return it;"),
("    *head = ++s->count;\n    "+S5+"\n","    *head = ++s->count;\n    "+S5+"\n    return &s->items[s->count - 1];\n"),
("""    /* The last command that was not an `R`. */
    uint8_t kind = 0;
    const uint8_t *text = NULL;
    size_t length = 0;
    /*@ loop invariant shelf(s) && i <= n && (1 + SIZE) * M <= i;
        loop assigns i,""","""    /* The tag that the last command other than `R` put on the shelf; NULL if that was a `D`: once more changes nothing. */
    struct item *last = NULL;
    /*@ loop invariant shelf(s) && i <= n && (1 + SIZE) * M <= i;
        loop invariant last == \\null || \\exists integer j; 0 <= j < s->count && last == s->items + j;
        loop assigns i, last,"""),
("""        if (in[i] != 'R') {
            kind = in[i];
            text = at;
            length = size;
        }
        if (kind == 'A') add(s, text, length);
        else if (kind == 'D') drop(s, text, length);
        else return 1;
""","""        if (in[i] == 'A') last = add(s, at, size);
        else if (in[i] == 'D') {
            drop(s, at, size);
            last = NULL;
        } else if (in[i] == 'R' && i) { /* not the first command */
            //@ ghost M++;
            if (last) last->times++;
            """+S5+"""
        } else return 1;
"""),
])
fix('C',[
("`M` is the number of `A` commands so far","`M` is the number of `A` and `B` commands so far"),
("s->slots == n / (1 + SIZE) + 1","s->slots == n / 2 + 1"),
("i <= n && (1 + SIZE) * M <= i","i <= n && 2 * M <= i"),
])
fix('D',[
("s->items[k].times <= M;","s->items[k].times <= MOST;"),
("""/* Doubles the count of the tag. */
""","""/* Doubles the count of the tag; it stays at `MOST` when it gets there. */
/*@ requires shelf(s) && tag(at, size);
    assigns s->heads[0 .. N], s->items[0 .. N];
    ensures shelf(s); */
"""),
("it->times = it->times * 2;","it->times = it->times > MOST / 2 ? MOST : it->times * 2;"),
])
fix('E',[
("""    requires P2: n <=""","""    requires P1_limit: limit == \\null || (\\valid_read(limit) && \\initialized(limit)); // it may be `used`
    requires P2: n <="""),
("""    *used = 0;
    if (limit && *limit < cap) cap = *limit;
""","""    if (limit && *limit < cap) cap = *limit; /* first: `limit` may be `used` */
    *used = 0;
"""),
])
fix('F',[
("""    predicate shelf(struct shelf *s) = layout(s) && heads(s) && nexts(s) && times(s) && tags(s); */""",
"""    predicate shelf(struct shelf *s) = layout(s) && heads(s) && nexts(s) && times(s) && tags(s);
    // What the output needs. Nothing about `heads`: it is already released then.
    predicate output(struct shelf *s) =
      \\valid(s) && s->count <= s->slots && \\valid(s->items + (0 .. s->slots - 1)) &&
      \\separated(s, s->items + (..), In + (..)) &&
      \\valid_read(In + (0 .. N - 1)) && written(In, N) && \\object_pointer(In) && tags(s); */"""),
("/*@ requires shelf(s) && \\valid(out +","/*@ requires output(s) && \\valid(out +"),
])
fix('G',[
("""        put(out + to, it->size, SIZE);
""","""        if (to > 65535) return false; /* the place does not fit in its 2 bytes */
        put(out + to, it->size, SIZE);
"""),
("        put(out + to + SIZE + 4, to, 2);","        //@ check to <= 65535;\n        put(out + to + SIZE + 4, to, 2);"),
])
b="""/* Whether no tag is left. */
static bool bare(const struct shelf *s) {
    for (size_t i = 0; i < s->count; i++)
        if (s->items[i].times) return false;
    return true;
}

"""
fix('H',[
(b,""),
("/*@ requires shelf(s) && M == 0 &&",b.replace("static","/*@ requires shelf(s);\n    assigns \\nothing; */\nstatic").replace("    for","    /*@ loop invariant i <= s->count;\n        loop assigns i; */\n    for")+"/*@ requires shelf(s) && M == 0 &&"),
("    return 0;\n","    return bare(s) ? 4 : 0;\n"),
("        if (!code && bare(&s)) return 4;\n",""),
])
