import re
p='/tmp/p18/mut/src/semantic_check.c'; s=open(p).read()
i=s.index("static void key_add(KeyWriter *w, uint64_t word)"); j=s.index("static size_t answer_bucket(")
b=s[i:j]; n=0; names=[]
fa=b.index("static void key_type(KeyWriter *w, NLTypeId type)")
head,b=b[:fa],b[fa:]
out=[]; k=0
# split flag bits in multi-part words, and wrap single words
def wrap(m):
    global n
    n+=1; names.append((n,m[2].replace('\n',' ').strip()[:60])); return f'key_add({m[1]}, XF({n}) ? 0 : ({m[2]}));'
b=re.sub(r'key_add\((&?w), ((?:[^;])*?)\);',wrap,b,flags=re.S)
def w2(m):
    global n
    n+=1; names.append((n,m[0].replace('\n',' ')[:60])); return f'if (!XF({n})) {m[0]}'
b=re.sub(r'key_(?:type|place|value|reference)\((?:&?w), (?:[^;{])*?\);(?=\n)',lambda m:w2(m),b)
def w3(m):
    global n
    n+=1; names.append((n,'cover: '+m[1][:50])); return m[0]
# facts
for a,c in (("if (!number_covers(&a->facts[i], &call->facts[i]) ||","if ((!XF(90) && !number_covers(&a->facts[i], &call->facts[i])) ||"),
 ("return known->known && asked->value == known->value;","return known->known && (XF(91) || asked->value == known->value);"),
 ("(!a.excludes_zero || (","(XF(92) || !a.excludes_zero || ("),("(!a.excludes_ones || (","(XF(93) || !a.excludes_ones || ("),
 ("return a.lower <= lower && upper <= a.upper &&","return (XF(94) || a.lower <= lower) && (XF(95) || upper <= a.upper) &&"),
 ("(t->is_exclusive && suspended(c, i + 1))","(t->is_exclusive && !XF(96) && suspended(c, i + 1))"),
 ("if (!meets)\n                continue;","if (!meets || XF(97))\n                continue;")):
    assert b.count(a)==1,a; b=b.replace(a,c)
s=s[:i]+"static bool XF(int k) { static int v = -1; if (v < 0) { const char *e = getenv(\"XF\"); v = e ? atoi(e) : 0; } return v == k; }\n"+head+b+s[j:]
s=s.replace("!body.artifact->x","")
s=s.replace("        !artifact->bodies[artifact->body_count - 1]->asked_caller &&","        (XF(98) || !artifact->bodies[artifact->body_count - 1]->asked_caller) &&")
open(p,'w').write(s)
names+=[(k,v) for k,v in zip(range(90,99),['facts all','known value','excl zero','excl ones','lower','upper','suspended','other live refs','asked_caller'])]
open('/tmp/p18/mutnames.txt','w').write('\n'.join(f'{a}\t{c}' for a,c in names)+'\n')
