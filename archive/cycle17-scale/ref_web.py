#!/usr/bin/env python3
"""ref_web.py: what the functions of web.nl that the port does not have must answer, written from their comments."""
import datetime
import html
import re
import urllib.parse
from email.utils import formatdate


def unescape(s, plus):
    """None for a broken escape or the byte 0 from an escape"""
    if re.search(rb'%(?![0-9A-Fa-f]{2})|%00', s): return None
    return urllib.parse.unquote_to_bytes(s.replace(b'+', b' ') if plus else s)


def path(s):
    p = unescape(s.split(b'?')[0], False)
    if not p or p[:1] != b'/': return None
    out = []
    parts = p[1:].split(b'/')
    for x in parts:
        if x == b'..':
            if not out: return None
            out.pop()
        elif x not in (b'', b'.'): out.append(x)
    return b'/' + b'/'.join(out) + (b'/' if out and parts[-1] in (b'', b'.', b'..') else b'')


def value(s, mark, name):
    """-2 if there is no such name"""
    for x in s.split(mark):
        x = x.lstrip(b' ')
        n, _, v = x.partition(b'=')
        if x and n == name: return unescape(v, mark == b'&')
    return -2


def encode(s): return b"".join(bytes([c]) if re.match(rb"[A-Za-z0-9._~-]", bytes([c])) else b"%%%02x" % c for c in s)


def route(table, p):
    lines = table.split(b'\n')
    if lines[-1] == b'': lines.pop()
    for n, l in enumerate(lines):
        r = b''.join(b'[^/]+' if x[:1] == b':' else b'(?s:.*)' if x == b'*' else re.escape(x) for x in re.findall(rb':[^/]*|\*|[^:*]+', l))
        if re.fullmatch(r, p): return n
    return -1


def has(s, word): return any(x.split(b';')[0].strip(b' \t\r').lower() == word for x in s.split(b','))


def etag(s):
    a, h, m = 2166136261, 16777619, 2**32
    for c in s:
        a = a % m * 16777619 + c
        h = h % m * 31 + a % 65521
    return (h % m) * m + a % m


def head(rng, content, seconds, close):
    n = len(content)
    status, first, count = 200, 0, n
    fits = lambda x: int(x) <= 18446744073709551609  # a number that does not fit makes the range one that can not be read
    m = re.fullmatch(rb'[^=]*=(\d*)-(.*)', rng) if b',' not in rng.partition(b'=')[2] else None
    if m and not m[1]:
        if m[2].isdigit() and fits(m[2]):
            k = min(int(m[2]), n)
            status, first, count = (206, n - k, k) if k else (416, 0, 0)
    elif m and fits(m[1]):  # the first number is judged before the last is read
        i = int(m[1])
        if i >= n: status, count = 416, 0
        elif not m[2]: status, first, count = 206, i, n - i
        elif m[2].isdigit() and fits(m[2]) and int(m[2]) >= i: status, first, count = 206, i, min(int(m[2]) - i + 1, n - i)
    t = b'HTTP/1.1 %d \r\n' % status + (b'Connection: close\r\n' if close else b'') + b'Date: ' + formatdate(seconds, usegmt=True).encode() + b'\r\n'
    t += b'ETag: "%016x"\r\n' % etag(content)
    if status == 206: t += b'Content-Range: bytes %d-%d/%d\r\n' % (first, first + count - 1, n)
    return t + b'Content-Length: %d\r\n\r\n' % count, first, count


def chunk(s): return b'%x\r\n' % len(s) + s + b'\r\n'
def escape(s): return html.escape(s.decode('latin1')).replace('&#x27;', '&#39;').encode('latin1')


def changed_since(s, t):
    m = re.fullmatch(rb'(?s)(.{5})(\d\d).(...).(\d{4}).(\d\d).(\d\d).(\d\d)(.{4})', s)
    names = b'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    if not m or m[3] not in names: return True
    d, y, h, mi, sec = (int(m[i]) for i in (2, 4, 5, 6, 7))
    mo = names.index(m[3]) + 1
    if not 1970 <= y or not 1 <= d <= 31 or h > 23 or mi > 59 or sec > 60: return True
    # a day that the month does not have counts on into the next month
    return t > ((datetime.date(y, mo, 1) - datetime.date(1970, 1, 1)).days + d - 1) * 86400 + h * 3600 + mi * 60 + sec


