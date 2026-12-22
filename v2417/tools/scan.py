import re,sys,pathlib
# C関数のうち、本体60行以下で確保と解放の両方を呼ぶものを列挙する（字句走査。構文解析ではない）
A={'musl':r'\b(malloc|calloc|realloc|strdup|strndup|open_memstream)\s*\(', 'sqlite':r'\b(sqlite3_?(Db)?(Malloc|Realloc|StrDup|StrNDup)\w*|sqlite3_(malloc|realloc|mprintf)\w*)\s*\(',
 'zlib':r'\b(ZALLOC|malloc|calloc)\s*\(', 'curl':r'\b(curlx?_)?(malloc|calloc|realloc|strdup|curlx_strdup|Curl_memdup0?|curl_maprintf)\s*\(', 'git':r'\b(malloc|calloc|xmalloc|xcalloc|xstrdup|xmemdupz|CALLOC_ARRAY|ALLOC_ARRAY)\s*\('}
F={'musl':r'\bfree\s*\(','sqlite':r'\bsqlite3_?(Db)?(Free|free)\w*\s*\(','zlib':r'\b(ZFREE|TRY_FREE|free)\s*\(','curl':r'\b(curlx?_)?(free|safefree|Curl_safefree)\s*\(','git':r'\b(free|FREE_AND_NULL)\s*\('}
root=pathlib.Path(sys.argv[1]); n={}
for p in sorted(root.rglob('*.c')):
    r=p.relative_to(root); k=r.parts[0]
    if k not in A or re.search(r'(^|/)(tests?|contrib|examples|t|regress)(/|$)',str(r)): continue
    L=p.read_text(errors='replace').split('\n'); i=0
    while i<len(L):
        if L[i].startswith('{') or (L[i].rstrip().endswith('{') and re.match(r'^[A-Za-z_].*\)\s*\{',L[i])):
            j=i
            while j<len(L) and not L[j].startswith('}'): j+=1
            b='\n'.join(L[i:j+1])
            if re.search(A[k],b) and re.search(F[k],b) and j-i<=60:
                s=i
                while s>0 and L[s-1].strip() and not L[s-1].lstrip().startswith(('*','/','#','}')) : s-=1
                h=' '.join(x.strip() for x in L[s:i+1])[:150]
                print(k,j-i+1,f'{r}:{s+1}-{j+1}',h,sep='\t'); n[k]=n.get(k,0)+1
            i=j
        i+=1
print(n,file=sys.stderr)
