"""本体の断りの分け方（#2596 段3）。種類は診断の名前ではなく、その1回の断りが付けた category で見る（両方の種類で出る名前が6つある）。
kind(名前, category) → 意味 / 値 / 記憶 / 形 / 対象外 / 内部。  「値」と「記憶」は『証明が足りない』だが、本当の誤りもこの名前で出る。
usage: refusal35.py codes35の出力   （一覧を種類ごとに出す）"""
import re,sys
VALUE=re.compile(r'^(SPAN-(ELEMENT|SUBSPAN)-BOUNDS|SPAN-COPY-LENGTH|RAW-BOUNDS|NUMERIC-CONVERSION-|INTEGER-(ARITHMETIC|SHIFT)-|USIZE-|UINTPTR-|ADDRESS-CONVERSION-)')
SHAPE=re.compile(r'(-JOIN-|JOIN-PRECISION$|^P14-LOOP-PRECISION|^P14-ZERO|CONTINUATION|-LIMIT$|^CONTROL-PATH|^NODE-LINK-MATCH|^P9-|^CUSTODY-MATCH|^ALLOCATED-(CHOICE|OUTCOME|LIVE-OUTCOME|RETURN|CAPTURE)|^P8-SIGNATURE|^P11-RECURSIVE|^ARRAY4-|^OWNER-CHOICE|^P193-(CALL-PRECISION|CALL-PROFILE|DEFINITION-PROFILE|SIGNATURE-PROFILE)|^INTEGER-TARGET|^UNCHECKED-(READ|VALUE)-PRECISION|^SUMMARY-)')
def kind(code,cat):
    if cat!='precision': return {'semantic':'意味','unsupported':'対象外'}.get(cat,'内部')
    return '値' if VALUE.search(code) else '形' if SHAPE.search(code) else '記憶'   # 分からない名前は、重い方に入れる
if __name__=='__main__':
    T={}
    for l in open(sys.argv[1]):
        c,k,n,m=l.rstrip('\n').split('\t')
        for q in k.split(','):
            if q not in('?','syntax','host'): T.setdefault(kind(c,q),[]).append((c,int(n)))
    for k,v in T.items(): print(f'## {k} {len(v)}'); print(' '.join(f'{c}({n})' if n else c for c,n in v))
