import re,sys,pathlib,csv
S=pathlib.Path('src'); ids=set(open('ids40').read().split())
rows=[l.rstrip('\n').split('\t') for l in open('functions.tsv')][1:]
BL=lambda m: re.sub(r'[^\n]',' ',m.group(0))
def clean(t): 
    t=re.sub(r'/\*.*?\*/|//[^\n]*',BL,t,flags=re.S)
    return re.sub(r'"(?:\\.|[^"\\\n])*"','""',t)
F={
'写す(memcpy/memmove系)':r'\b(memcpy|memmove|__aligned_memcpy|zmemcpy)\s*\(',
'写すループ':r'\*\w+\+\+\s*=\s*\*\w+\+\+',
'埋める(memset)':r'\b(memset|zmemzero|bzero)\s*\(',
'比べる(memcmp)':r'\b(memcmp|zmemcmp|timingsafe_bcmp)\s*\(',
'印まで探す(strlen/strchr/memchr)':r'\b(strlen|strchr|strrchr|memchr|strcmp|strncmp|strstr|strcspn|strspn|strcpy|strcat|sqlite3_stricmp|sqlite3StrICmp|curl_strn?equal|strnlen|sqlite3Strlen30|__strchrnul)\s*\(',
'消えない消去':r'\b(explicit_bzero|memset_s|SecureZeroMemory|OPENSSL_cleanse)\s*\(',
'確保(malloc系)':r'\b(\w*_?malloc|\w*memdup\w*|\w*strdup\w*|ZALLOC|sqlite3\w*Malloc(?!Zero|Size)\w*|sqlite3DbMallocRaw\w*|sqlite3_malloc\w*)\s*\(',
'確保(ゼロ)':r'\b(\w*calloc|sqlite3\w*MallocZero\w*|sqlite3DbMallocZero\w*)\s*\(',
'realloc':r'\b\w*(realloc|Realloc)\w*\s*\(',
'並び指定・使える大きさ':r'\b(aligned_alloc|posix_memalign|memalign|malloc_usable_size|sqlite3\w*MallocSize)\s*\(',
'alloca/VLA':r'\balloca\s*\(',
'局所の配列(初期化なし)':r'^\s+(?:unsigned |signed |const |struct )*\w+\s+\*?\w+\s*\[[^\]]+\](?:\[[^\]]+\])*\s*(?:,[^;=]*)?;',
'局所の配列(初期化あり)':r'^\s+(?:static )?(?:unsigned |signed |const |struct )*\w+\s+\w+\s*\[[^\]]*\]\s*=',
'ビット演算':r'(?<![&(,=]\s)(?<!&)&(?!&)(?=\s*(?:0x|\d|~|\(|[A-Z_]{3,}|mask|\w*[mM]ask))|\|=|&=|\^=|~\w|~\(|[\w)\]]\s*\^\s*[\w(]|[\w)\]]\s*\|\s(?!\|)|[\w)\]]\s+\|\s*[\w(]|[\w)\]]\|[\w(]',
'シフト':r'<<|>>',
'バイト組立て':r'<<\s*(8|16|24)\b|>>\s*(8|16|24)\b',
'回転':r'\b(rol|ror|ROL|ROR|rotl|rotr)\w*\s*\(',
'0の数':r'\b(a_ctz\w*|a_clz\w*|__builtin_c[tl]z\w*|ffs\w*)\s*\(',
'桁あふれ検出':r'__builtin_\w+_overflow|\b(SIZE_MAX|INT_MAX|LONG_MAX|UINT_MAX|PTRDIFF_MAX|LLONG_MAX|OFF_T_MAX|CURL_OFF_T_MAX)\b\s*[-/]|sqlite3(Add|Sub|Mul)Int64',
'switch':r'\bswitch\s*\(',
'switchの落下':r'fall\s?-?through|FALLTHROUGH',
'goto':r'\bgoto\s+\w+',
'分岐の見込み':r'\b(likely|unlikely|__builtin_expect|ALWAYS|NEVER)\s*\(',
'到達しない':r'__builtin_unreachable|\bassert\s*\(\s*0\s*\)|NEVER_REACHED|DEBUGASSERT\s*\(\s*0',
'restrict':r'\brestrict\b|__restrict',
'volatile':r'\bvolatile\b',
'アトミック':r'\ba_(cas|swap|inc|dec|fetch_add|store|barrier|or|and)\w*\s*\(|AtomicLoad|AtomicStore|__sync_|__atomic_',
'可変長引数':r'\bva_(list|start|arg|end)\b',
'書き換わるstatic':r'^\s+static\s+(?!const)\w',
'setjmp':r'\b_*(set|long)jmp\s*\(',
'関数ポインタ呼出し':r'\(\s*\*\s*[\w.>-]+\s*\)\s*\(|->x[A-Z]\w+\s*\(',
'可変長の末尾配列':r'\[\s*\]\s*;|\bsizeof\s*\*?\s*\(?\*?\w+\)?\s*\+\s*',
'浮動小数点の読み替え/union':r'\bunion\b',
}
def body(r):
    i,ver,f,n,a,b=r[:6]; d=next(p for p in S.iterdir() if p.name==ver)
    return '\n'.join((d/f).read_text(errors='replace').split('\n')[int(a)-1:int(b)])
B={r[0]:body(r) for r in rows}
if __name__=='__main__':
    for k,rx in F.items():
        h=[i for i,t in B.items() if re.search(rx,t if k=='switchの落下' else clean(t),re.M)]
        print(f"{k}\t{len(h)}/200\t{len([i for i in h if i in ids])}/40\t{' '.join(i for i in h if i in ids)}")
