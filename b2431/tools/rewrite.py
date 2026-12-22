"""Mechanically rewrite accepted programs (left) to the equivalent form (right)."""
import re

def match_brace(t, i):
    d = 0
    for j in range(i, len(t)):
        if t[j] == '{': d += 1
        elif t[j] == '}':
            d -= 1
            if not d: return j
    raise ValueError

def functions(t):
    """(start, name, params, result, body_open, body_close)"""
    for m in re.finditer(r"\bfn\s+(\w+)\s*\(", t):
        d, i = 1, m.end()
        while d:
            d += {'(': 1, ')': -1}.get(t[i], 0); i += 1
        params = t[m.end():i-1]
        o = t.index('{', i)
        # a result type has no brace
        res = t[i:o].strip()
        yield m.start(), m[1], params, res[2:].strip() if res.startswith('->') else 'unit', o, match_brace(t, o)

def split(params):
    out, d, cur = [], 0, ''
    for ch in params:
        if ch in '<(': d += 1
        if ch in '>)': d -= 1
        if ch == ',' and not d: out.append(cur); cur = ''
        else: cur += ch
    if cur.strip(): out.append(cur)
    return [tuple(x.strip() for x in p.split(':', 1)) for p in out]

def sums(t):
    r = {}
    for m in re.finditer(r"\bsum\s+(\w+)\s*\{([^}]*)\}", t):
        r[m[1]] = {v.split('(')[0].strip(): v.split('(', 1)[1].rsplit(')', 1)[0].strip() if '(' in v else None
                   for v in split_plain(m[2])}
    return r

def split_plain(s):
    out, d, cur = [], 0, ''
    for ch in s:
        if ch in '<(': d += 1
        if ch in '>)': d -= 1
        if ch == ',' and not d: out.append(cur); cur = ''
        else: cur += ch
    if cur.strip(): out.append(cur)
    return out

def in_loan(t, select=r"try_allocate_one"):
    """Line 1: open an unrelated scalar loan around the body and use it in every arm."""
    edits = []
    for s, name, params, res, o, c in functions(t):
        body = t[o+1:c]
        if not re.search(select, body): continue
        if re.search(r"\breturn\b", body): return None, 'explicit Return cannot leave a loan (19.1)'
        if re.search(r"\bref<|ptr<|LifetimeDomain|Allocation|RawBytes|OneBacking", res): return None, 'result carries an authority'
        n = [0]
        def arm(m):
            n[0] += 1
            return m[0] + f" let nl_g{n[0]} = read(nl_guard); assert(nl_g{n[0]} == u8(7));"
        body = re.sub(r"=>\s*\{", arm, body)
        edits.append((o, c, "{ let nl_held = u8(7); loan_read(nl_held) { |nl_guard|" + body + "} }"))
    if not edits: return None, 'no site'
    for o, c, b in reversed(edits): t = t[:o] + b + t[c+1:]
    return t, None

def borrowed(t):
    """Line 2: every by-value sum parameter that a body matches becomes a ref;
    a by-value wrapper keeps all callers and expected values unchanged."""
    S = sums(t); edits = []
    for s, name, params, res, o, c in functions(t):
        body = t[o+1:c]; ps = split(params)
        for i, (p, ty) in enumerate(ps):
            base = re.sub(r"\s", "", ty)
            opt = re.fullmatch(r"Option<(\w+)>", base)
            if base not in S and not opt: continue
            hits = list(re.finditer(rf"\bmatch\s+{p}\s*\{{", body))
            if len(hits) != 1 or len(re.findall(rf"\b{p}\b", body)) != 1: continue
            a = hits[0].end() - 1; b = match_brace(body, a)
            inner = body[a+1:b]
            # only this match's own arms, at depth zero
            out, j, k = '', 0, 0
            while True:
                m = re.compile(r"\s*,?\s*(\w+)\s*(?:\(\s*(\w+)\s*\))?\s*=>\s*\{").match(inner, j)
                if not m: break
                e = match_brace(inner, m.end()-1)
                blk = inner[m.end():e]
                if m[2] and m[2] != '_':
                    out += f"\n{m[1]}(nl_p{k}) => {{ let {m[2]} = read(nl_p{k});{blk}}},"
                else:
                    out += f"\n{m[1]}{'(_)' if m[2] else ''} => {{{blk}}},"
                k += 1; j = e + 1
            if inner[j:].strip(' \n,'): continue
            nb = body[:a+1] + out + body[b:]
            np = ', '.join(f"{q}: {'ref<read,'+u+'>' if n == i else u}" for n, (q, u) in enumerate(ps))
            call = ', '.join('nl_r' if n == i else q for n, (q, u) in enumerate(ps))
            edits.append((s, c, f"fn {name}_borrowed({np}) -> {res} {{{nb}}}\n"
                f"fn {name}({params}) -> {res} {{ loan_read({p}) {{ |nl_r| {name}_borrowed({call}) }} }}"))
            break
    if not edits: return None, 'no site'
    for s, c, b in reversed(edits): t = t[:s] + b + t[c+1:]
    return t, None

def helper(t):
    """Line 3: each direct read/replace/store of a ref payload moves to a helper."""
    S = sums(t); need = {}; out = t; done = False
    arms = []
    for ty, vs in S.items():
        for v, pay in vs.items():
            if pay: arms.append((v, pay))
    for pay in set(re.findall(r"Option<([\w]+)>", t)): arms.append(('Some', pay))
    names = {}
    for v, pay in arms: names.setdefault(v, set()).add(pay)
    pos = []
    for v, pays in names.items():
        if len(pays) != 1: continue
        pay = next(iter(pays))
        for m in re.finditer(rf"\b{v}\((\w+)\)\s*=>\s*\{{", t):
            e = match_brace(t, m.end()-1); p = m[1]
            for x in re.finditer(rf"\b(read|replace|store)\(\s*{p}\s*([,)])", t[m.end():e]):
                pos.append((m.end()+x.start(), m.end()+x.start()+len(x[1]), x[1], pay))
    if not pos: return None, 'no site'
    for a, b, op, pay in sorted(set(pos), reverse=True):
        h = f"nl_{op}_" + re.sub(r"\W", "_", pay)
        need[h] = (op, pay); out = out[:a] + h + out[b:]
    pre = ''
    for h, (op, pay) in need.items():
        if op == 'read': pre += f"fn {h}(q: ref<read,{pay}>) -> {pay} {{ read(q) }}\n"
        if op == 'replace': pre += f"fn {h}(q: ref<write,{pay}>, v: {pay}) -> {pay} {{ replace(q, v) }}\n"
        if op == 'store': pre += f"fn {h}(q: ref<write,{pay}>, v: {pay}) -> unit {{ store(q, v); unit }}\n"
    return pre + out, None
RULES = {'1': in_loan, '1c': lambda t: in_loan(t, r"\b(match|if)\b"), '2': borrowed, '3': helper}

def if_match(t):
    """Each `if (cond) {A} else {B}` with a normal bool condition becomes a match on a two-variant sum."""
    n=[0]; out=t; pos=0
    while True:
        m=re.compile(r"\bif\s*\(").search(out,pos)
        if not m: break
        d,i=1,m.end()
        while d: d+={'(':1,')':-1}.get(out[i],0); i+=1
        cond=out[m.end():i-1]
        a=re.compile(r"\s*\{").match(out,i)
        if not a: pos=m.end(); continue
        a=a.end()-1; ae=match_brace(out,a)
        e=re.compile(r"\s*else\s*\{").match(out,ae+1)
        if not e: pos=m.end(); continue
        b=e.end()-1; be=match_brace(out,b)
        new=f"match nl_side({cond}) {{ NlYes => {out[a:ae+1]}, NlNo => {out[b:be+1]}, }}"
        out=out[:m.start()]+new+out[be+1:]; pos=m.start()+20; n[0]+=1
    if not n[0]: return None,'no site'
    return out+"\nsum NlSide { NlYes, NlNo }\nfn nl_side(c: bool) -> NlSide { if (c) { NlSide::NlYes } else { NlSide::NlNo } }\n",None
RULES['ifm']=if_match
