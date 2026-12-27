"""Makes a compiler that tells which single item of the key ever keeps two calls apart, and whether their answers then differ."""
import re
p='/tmp/p18/mut/src/semantic_check.c'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
i=s.index("/* A world numbers the refs and spans that it meets"); j=s.index("static bool answer_covers(")
b=s[i:j]; n=0; names=[]
def tag(m):
    global n
    n+=1; names.append((n,re.sub(r'\s+',' ',m[2])[:90])); return f'key_tag({m[1]}, {n}, {m[2]});'
b=re.sub(r'key_add\((&?w), ((?:[^;])*?)\);',tag,b,flags=re.S)
s=s[:i]+"static void key_tag(KeyWriter *w, uint64_t t, uint64_t word)\n{\n    key_add(w, t);\n    key_add(w, word);\n}\n"+b+s[j:]
r("static bool answer_covers(","""static void disc(const CallAnswers *as, const CallAnswer *key, bool good);
static bool answer_covers(""")
r("""/* Leaves what the same call has left before. */""","""static void disc(const CallAnswers *as, const CallAnswer *key, bool good)
{
    unsigned char seen[4096] = {0};
    for (const CallAnswer *a = as->of[key->function]; a; a = a->next_same) {
        if (a->key_count != key->key_count || a->fact_count != key->fact_count)
            continue;
        size_t differ = 0, tag = 0;
        uint64_t mask = 0;
        for (size_t i = 0; i < a->key_count; i += 2) {
            if (a->key[i] != key->key[i]) { differ = 99; break; }
            if (a->key[i + 1] != key->key[i + 1]) {
                if (!differ || tag != key->key[i]) ++differ;
                tag = key->key[i];
                mask |= a->key[i + 1] ^ key->key[i + 1];
            }
        }
        if (differ != 1) continue;
        bool facts = true;
        for (size_t i = 0; facts && i < a->fact_count; ++i)
            facts = number_covers(&a->facts[i], &key->facts[i]) && number_covers(&key->facts[i], &a->facts[i]);
        if (!facts) continue;
        const bool same = good && same_answer(a, key);
        const size_t bit = tag * 2 + same;
        if (seen[bit]) continue;
        seen[bit] = 1;
        fprintf(stderr, "DISC %zu mask %jx %s %s\\n", tag, (uintmax_t)mask, same ? "same" : good ? "OTHER" : "REFUSED", "");
    }
}

/* Leaves what the same call has left before. */""")
r("    if (found) {\n        if (caller->status","    if (!found)\n        disc(answers, key, ok && noted);\n    if (found) {\n        if (caller->status")
r("        } else if (noted) {","        } else if (noted) {",0) if 0 else None
open(p,'w').write(s)
open('/tmp/p18/discnames.txt','w').write('\n'.join(f'{a}\t{c}' for a,c in names)+'\n')
