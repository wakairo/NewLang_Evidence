import sys
p=sys.argv[1]+'/src/semantic_check.c'; s=open(p).read()
a='''    all->telling = false;
    answers_free(&answers);
    trial->wide = check->wide;'''
assert s.count(a)==1
s=s.replace(a,'''    fprintf(stderr, "TRY %s by=%s search=%d pass=%d used=%zu code=%s\\n", check->context->functions[function - 1].name, telling ? "summaries" : "bodies", (int)search, passes, (size_t)(trial->proofs.used - check->proofs.used), passes || !trial->diagnostic.diagnostic.code ? "-" : trial->diagnostic.diagnostic.code);
'''+a)
open(p,'w').write(s)
