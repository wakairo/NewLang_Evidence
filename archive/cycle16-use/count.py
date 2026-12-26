#!/usr/bin/env python3
"""count.py OUT.tsv PROJECT DIR[,DIR] FLAGS... : in how many C functions would the rows of the gap table (#2548) be met, had they been written in Pank?

Reads the C with libclang (pip install libclang). One line per function: project, file, line, name, tokens, then the uses of each form.
What is counted is the C form that needs the row, not the row itself:
  R6    p->a.b            a field of a struct inside a struct, through a pointer (a is a struct, not a union)
  R6m   of these, where the value is written, or its address is taken
  R7    p->next->x        an object reached through a pointer that was itself read from memory (directly, or by way of one local)
  R8    x = f() / y = g() one local or the result gets an owner from two calls of allocating functions, in the two arms of an if or ?:
  R10   p == q            two pointers to a struct (or void) compared, neither of them NULL, for equality
  R10c  p == end          the same with pointers to numbers, characters or pointers: mostly positions in one buffer, an index in Pank
  R10i  (uintptr_t)p      a pointer made a number
  own[] free(a[i])        an array of fixed length whose elements are let go of in a loop (consume_array)
  own1  free(a[0])        the same, with a constant index
  R4    x << n            an unsigned value shifted by an amount that is not a constant
  R5    -x                unsigned value negated
  elem  f(&a[i])          the address of one struct in an array given to a function, index not a constant
  elemc f(&a[i])          the same with elements that are numbers, characters or pointers: mostly the rest of a buffer, a span in Pank
  match switch (a[i].k)   a switch on a field of an element
"""
import glob
import os
import re
import sys
import clang.cindex as cx
K, T = cx.CursorKind, cx.TypeKind
cx.conf.lib.clang_getCursorBinaryOperatorKind.argtypes = cx.conf.lib.clang_getCursorUnaryOperatorKind.argtypes = [cx.Cursor]
COLS = 'R6 R6m R7 R8 R10 R10c R10i own[] own1 R4 R5 elem elemc match'.split()
ALLOC = re.compile(r'(?i)(alloc|strdup|strndup|memdup|_new|New|Create|_dup$|^new_|_create)')
FREE = re.compile(r'(?i)(free|close|release|destroy|unref|delete|finalize|cleanup|deinit|dispose)')


def bare(c):
    while c.kind in (K.UNEXPOSED_EXPR, K.PAREN_EXPR, K.CSTYLE_CAST_EXPR):
        k = [x for x in c.get_children() if x.kind != K.TYPE_REF]
        if not k: break
        c = k[-1]
    return c


def isptr(t): return t.get_canonical().kind == T.POINTER


def record(t):
    t = t.get_canonical(); d = t.get_declaration()
    return t.kind == T.RECORD and d.kind == K.STRUCT_DECL


def kids(c): return list(c.get_children())


BINARY = {8: '<<', 14: '==', 15: '!=', 22: '=', 28: '<<='}


def op(c): return BINARY.get(cx.conf.lib.clang_getCursorBinaryOperatorKind(c), '')


UNARY = dict(enumerate('- PostInc PostDec PreInc PreDec AddrOf Deref Plus Minus Not LNot'.split()))


def unary(c): return UNARY.get(cx.conf.lib.clang_getCursorUnaryOperatorKind(c), '') if c.kind == K.UNARY_OPERATOR else ''


def null(c):
    b = c
    while True:
        if b.kind in (K.INTEGER_LITERAL, K.GNU_NULL_EXPR): return True
        k = kids(b)
        if b.kind not in (K.UNEXPOSED_EXPR, K.PAREN_EXPR, K.CSTYLE_CAST_EXPR) or not k: return False
        b = k[-1]


def constant(c): return all(x.kind in (K.INTEGER_LITERAL, K.CHARACTER_LITERAL, K.PAREN_EXPR, K.UNEXPOSED_EXPR, K.BINARY_OPERATOR, K.UNARY_OPERATOR, K.CSTYLE_CAST_EXPR, K.TYPE_REF, K.CXX_UNARY_EXPR) or
                                      x.kind == K.DECL_REF_EXPR and x.referenced and x.referenced.kind == K.ENUM_CONSTANT_DECL for x in c.walk_preorder())


def unsigned(t): return t.get_canonical().kind in (T.UINT, T.ULONG, T.ULONGLONG, T.USHORT, T.UCHAR)


def loaded(c):
    """is this pointer value read from memory: a field, or an element of an array of pointers"""
    c = bare(c)
    return c.kind in (K.MEMBER_REF_EXPR, K.ARRAY_SUBSCRIPT_EXPR) and isptr(c.type)


def through(c):
    """the base chain a.b.c goes down to a pointer: p->a.b"""
    k = kids(c)
    if not k: return False
    b = bare(k[0])
    return isptr(b.type) or (b.kind == K.MEMBER_REF_EXPR and through(b))


def callee(c):
    if c.kind != K.CALL_EXPR: return ''
    return c.spelling or (bare(kids(c)[0]).spelling if kids(c) else '')


def owners(arm):
    """(target, line) of allocations in one arm"""
    r = set()
    for x in arm.walk_preorder():
        if x.kind == K.BINARY_OPERATOR and op(x) == '=':
            a, b = kids(x); b = bare(b)
            if b.kind == K.CALL_EXPR and isptr(b.type) and ALLOC.search(callee(b)): r.add(' '.join(t.spelling for t in a.get_tokens()))
        if x.kind == K.RETURN_STMT and kids(x):
            b = bare(kids(x)[0])
            if b.kind == K.CALL_EXPR and isptr(b.type) and ALLOC.search(callee(b)): r.add('return')
    return r


def count(f):
    n = dict.fromkeys(COLS, 0); fromfield = set()
    nodes = list(f.walk_preorder())
    for x in nodes:
        if x.kind == K.VAR_DECL and kids(x) and isptr(x.type) and loaded(kids(x)[-1]): fromfield.add(x.get_usr() or x.hash)
        if x.kind == K.BINARY_OPERATOR and op(x) == '=':
            a, b = kids(x); a = bare(a)
            if a.kind == K.DECL_REF_EXPR and isptr(a.type) and loaded(b) and a.referenced: fromfield.add(a.referenced.get_usr() or a.referenced.hash)

    def walk(c, loop, wrote):
        k = kids(c); kind = c.kind
        if kind == K.MEMBER_REF_EXPR and k:
            b = bare(k[0])
            if b.kind == K.MEMBER_REF_EXPR and record(b.type) and through(b):
                n['R6'] += 1; n['R6m'] += wrote
            if isptr(b.type) and record(b.type.get_canonical().get_pointee()) and (loaded(b) or b.kind == K.DECL_REF_EXPR and b.referenced and (b.referenced.get_usr() or b.referenced.hash) in fromfield): n['R7'] += 1
        if kind == K.IF_STMT and len(k) == 3 or kind == K.CONDITIONAL_OPERATOR:
            if kind == K.IF_STMT: n['R8'] += len(owners(k[1]) & owners(k[2]))
            else:
                a, b = bare(k[1]), bare(k[2]); n['R8'] += all(z.kind == K.CALL_EXPR and isptr(z.type) and bool(ALLOC.search(callee(z))) for z in (a, b))
        if kind in (K.BINARY_OPERATOR, K.COMPOUND_ASSIGNMENT_OPERATOR) and len(k) == 2:
            o = op(c)
            if o in ('==', '!=') and isptr(k[0].type) and isptr(k[1].type) and not null(k[0]) and not null(k[1]): n['R10' if k[0].type.get_canonical().get_pointee().kind in (T.RECORD, T.VOID) else 'R10c'] += 1
            if o in ('<<', '<<=') and unsigned(k[0].type) and not constant(k[1]): n['R4'] += 1
        if kind == K.CSTYLE_CAST_EXPR and k:
            s = k[-1]
            while s.kind in (K.UNEXPOSED_EXPR, K.PAREN_EXPR) and kids(s): s = kids(s)[-1]
            if isptr(s.type) and c.type.get_canonical().kind in (T.INT, T.UINT, T.LONG, T.ULONG, T.LONGLONG, T.ULONGLONG) and s.kind != K.INTEGER_LITERAL: n['R10i'] += 1
        un = unary(c)
        if un == 'Minus' and unsigned(c.type) and not constant(c): n['R5'] += 1
        if kind == K.CALL_EXPR:
            args = list(c.get_arguments())
            for a in args:
                a = bare(a)
                if unary(a) == 'AddrOf':
                    e = bare(kids(a)[0])
                    if e.kind == K.ARRAY_SUBSCRIPT_EXPR and not constant(kids(e)[1]): n['elem' if e.type.get_canonical().kind == T.RECORD else 'elemc'] += 1
            if FREE.search(callee(c)):
                for a in args:
                    a = bare(a)
                    if a.kind == K.UNARY_OPERATOR: a = bare(kids(a)[0])
                    while a.kind == K.MEMBER_REF_EXPR and kids(a): a = bare(kids(a)[0])
                    if a.kind == K.ARRAY_SUBSCRIPT_EXPR:
                        s, i = kids(a)
                        s = s if s.type.get_canonical().kind == T.CONSTANTARRAY else bare(s)
                        if s.type.get_canonical().kind == T.CONSTANTARRAY and a.type.get_canonical().kind in (T.POINTER, T.RECORD): n['own1' if constant(i) else 'own[]'] += loop or constant(i)
        if kind == K.SWITCH_STMT and k:
            e = bare(k[0])
            if e.kind == K.MEMBER_REF_EXPR and kids(e) and bare(kids(e)[0]).kind == K.ARRAY_SUBSCRIPT_EXPR: n['match'] += 1
        for i, x in enumerate(k):
            w = kind == K.UNARY_OPERATOR and un in ('AddrOf', 'PreInc', 'PostInc', 'PreDec', 'PostDec') or i == 0 and (kind == K.COMPOUND_ASSIGNMENT_OPERATOR or kind == K.BINARY_OPERATOR and op(c) == '=') or wrote and kind == K.PAREN_EXPR
            walk(x, loop or kind in (K.FOR_STMT, K.WHILE_STMT, K.DO_STMT), bool(w))
    walk(f, False, False)
    return n


def main():
    out, project, dirs, flags = sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4:]
    ix, seen, rows, bad, files = cx.Index.create(), set(), [], 0, 0
    for d in dirs:
        for p in sorted(glob.glob(d + '/*.c') if os.path.isdir(d) else [d]):
            tu = ix.parse(p, ['-std=gnu11', '-w', *flags]); files += 1
            if any(x.severity >= 3 for x in tu.diagnostics):
                bad += 1; continue
            for f in tu.cursor.get_children():
                if f.kind != K.FUNCTION_DECL or not f.is_definition() or not f.location.file or f.location.file.name.startswith('/usr'): continue
                key = (os.path.basename(f.location.file.name), f.location.line)
                if key in seen: continue
                seen.add(key); n = count(f)
                rows.append('\t'.join(map(str, (project, *key, f.spelling, sum(1 for _ in f.get_tokens()), *n.values()))))
    new = not os.path.exists(out)
    with open(out, 'a') as o:
        if new: o.write('\t'.join(('project', 'file', 'line', 'function', 'tokens', *COLS)) + '\n')
        o.write('\n'.join(rows) + '\n')
    print(f'{project}: {files} files, {bad} left out because they do not parse here, {len(rows)} functions')


sys.setrecursionlimit(100000)
main()
