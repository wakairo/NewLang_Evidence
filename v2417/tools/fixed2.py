# scan.tsv のうち「sizeof だけの固定長確保」を含むものを数え、確保がすべて固定長の関数を示す
import re,sys
for l in open(sys.argv[1]):
    k,n,loc,h=l.rstrip('\n').split('\t'); f,r=loc.rsplit(':',1); a,b=map(int,r.split('-'))
    t='\n'.join(open('/tmp/v/src/'+f,errors='replace').read().split('\n')[a-1:b])
    al=re.findall(r'\b(?:curlx_|x)?(?:m|c)alloc\s*\(([^;]*?)\)\s*;|\b(?:sqlite3\w*?[mM]alloc\w*|ZALLOC)\s*\(([^;]*?)\)\s*;|\b(CALLOC_ARRAY)\(',t)
    s=[x[0] or x[1] or x[2] for x in al]
    if s and all('sizeof' in x for x in s) and not re.search(r'strdup|StrDup|mprintf|realloc|Realloc|memdup',t):
        print(k,n,loc,len(s),' | '.join(s)[:140],sep='\t')
