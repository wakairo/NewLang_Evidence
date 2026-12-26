#!/usr/bin/env python3
"""inputs.py dir: made-up text. u: 1 character in 30 is not ASCII. a: ASCII only.
m: words alternate between ASCII and other scripts (short ranges). x: any byte."""
import random, sys
from pathlib import Path
d = Path(sys.argv[1]); d.mkdir(exist_ok=True); r = random.Random(2529)
W = [''.join(r.choice('etaoinshrdlucmfwypvbgkjqxz') for _ in range(r.randint(2, 10))) for _ in range(3000)]
J = [''.join(r.choice('範囲検査型値語録音数書式éüñßд') for _ in range(r.randint(1, 4))) for _ in range(300)]
def text(n, share):
    out, size = [], 0
    while size < n:
        w = [r.choice(J) if r.random() < share else r.choice(W) for _ in range(r.randint(3, 14))]
        out.append(('\t' if r.random() < .05 else '') + ' '.join(w)); size += len(out[-1]) + 1
    return '\n'.join(out) + '\n'
(d/'u').write_text(text(2_000_000, .08)); (d/'a').write_text(text(2_000_000, 0)); (d/'m').write_text(text(1_000_000, .5))
for i in range(40):
    k = r.choice([1, 7, 300, 5000, 300000]); c = r.choice([bytes(range(256)), b'a \n\t\r\b\x0b\x0c\0\x7f', 'aé範\u200b\u0301 \t\b\r\n'.encode() ])
    (d/f'x{i:02}').write_bytes(bytes(r.choice(c) for _ in range(k)))
