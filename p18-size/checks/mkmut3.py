"""writes /tmp/p18/mut/src/semantic_check.c: XF=n removes item n of the key or of the conditions; names to mutnames3.txt"""
import re
s=open('/tmp/p18/proto/src/semantic_check.c').read()
i=s.index("static void key_place(KeyWriter *w, NLPlaceId id)"); j=s.index("/* Whether everything that `known` allows")
b=s[i:j]; n=0; names=[]
b=b.replace('        w->failed = c->occurrences[i].live &&\n                    nl_fixed_contains(c, id, c->occurrences[i].root);','        if (c->occurrences[i].live && nl_fixed_contains(c, id, c->occurrences[i].root)) {\n            w->failed = true;\n        }').replace('p->placement.region)\n        w->failed = true;','p->placement.region) {\n        w->failed = true; }')
def new(t):
    global n
    n+=1; names.append((n,' '.join(t.split())[:80])); return n
fn=lambda pos,t:re.findall(r'\n?(?:static )[\w ]+\*?(\w+)\(',t[:pos])[-1]
# split bits of flag words
def word(m):
    w,e=m[1],m[2]
    parts=[p.strip() for p in e.split('|')] if '(uint64_t)' in e and '|' in e else [e]
    where=fn(m.start(),b)
    return f'key_add({w}, '+' | '.join(f'(XF({new(where+": "+p)}) ? 0 : ({p}))' for p in parts)+');'
b0=b; b=re.sub(r'key_add\((&?w), ((?:[^;])*?)\);',word,b,flags=re.S)
b=re.sub(r'(?<=\n)( +)(key_(?:type|place|value|reference)\((?:&?w), (?:[^;{])*?\);)',lambda m:f'{m[1]}if (!XF({new(fn(m.start(),b)+": "+m[2])})) {m[2]}',b)
# conditions that lead to no answer
def cond(m):
    c=m[2]; where=fn(m.start(),b)
    parts=[];d=0;cur=''
    k=0
    while k<len(c):
        if c[k]=='(':d+=1
        if c[k]==')':d-=1
        if d==0 and c[k:k+2]=='||': parts.append(cur);cur='';k+=2;continue
        cur+=c[k];k+=1
    parts.append(cur)
    return m[1]+'if ('+' || '.join(f'GD({new(where+" guard: "+p)}, {p.strip()})' for p in parts)+')'+m[3]
for tail in (r'( \{\s+w->failed = true;)',r'(\n\s+return NULL;)',r'(\n\s+return false;)',r'(\n\s+continue;)',r'(\n\s+w\.failed = true;)'):
    b=re.sub(r'(\n +)if \(((?:[^;{}])*?)\)'+tail,cond,b,flags=re.S)
s=s[:i]+'static bool XF(int k) { static bool on[99], read; if (!read) { read = true; const char *e = getenv("XF"); while (e && *e) { on[strtol(e, (char **)&e, 10)] = true; if (*e) ++e; } } return on[k]; }\nstatic bool gd(int k, bool holds) { static FILE *f; static bool once; if (holds && !once) { once = true; const char *e = getenv("GF"); f = e ? fopen(e, "a") : NULL; } if (holds && f) fprintf(f, "%d\\n", k); return holds && !XF(k); }\n#define GD(k, ...) gd(k, (__VA_ARGS__))\n'+b+s[j:]
for a,c in (("!artifact->bodies[artifact->body_count - 1]->asked_caller &&","(XF(%d) || !artifact->bodies[artifact->body_count - 1]->asked_caller) &&"),
 ("return known->known && asked->value == known->value;","return known->known && (XF(%d) || asked->value == known->value);"),
 ("(!a.excludes_zero || (","(XF(%d) || !a.excludes_zero || ("),("(!a.excludes_ones || (","(XF(%d) || !a.excludes_ones || ("),
 ("return a.lower <= lower && ","return (XF(%d) || a.lower <= lower) && "),("upper <= a.upper &&\n","(XF(%d) || upper <= a.upper) &&\n"),
 ("if (!number_covers(&a->facts[i], &call->facts[i]) ||","if ((!XF(%d) && !number_covers(&a->facts[i], &call->facts[i])) ||")):
    assert s.count(a)==1,a; s=s.replace(a,c%new(a))
s=s.replace('a->work < CHEAP_WORK','a->work < (getenv("XC") ? 0 : CHEAP_WORK)')
open('/tmp/p18/mut/src/semantic_check.c','w').write(s)
open('/tmp/p18/mutnames3.txt','w').write(''.join(f'{a}\t{c}\n' for a,c in names)); open('/tmp/p18/mutn','w').write(str(n))
