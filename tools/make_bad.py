"""good/ の写しに誤りを一つだけ入れて bad/ を作り、期待（手で書いた場所と種類）を expected/bad.tsv に置く。"""
import pathlib
R=pathlib.Path(__file__).resolve().parent.parent
# 番号, 元, 変える前, 変えた後, 誤りの操作のある行の目印, 種類, 説明, 区分(m=同じ関数を何度も呼ぶ r=再帰 L=大きい)
B=[
('B01','S01','if (i < n) {','if (i <= n) {','let c = read(element(text, i));','範囲の外','i が長さと等しい時に element','m'),
('B02','S02','if (read(element(text, last)) == u8(32)) { continue(last); }','if (read(element(text, j)) == u8(32)) { continue(last); }','read(element(text, j))','範囲の外','最初の周で j は長さと等しい','m'),
('B03','S03','if (value < i64(0) || value > i64(2147483648)) {','if (value < i64(0)) {','value * i64(10)','桁あふれ','桁数の多い入力で i64 の積が範囲を超える','m'),
('B04','S04','store(element(out, at), digit_char','store(element(out, left), digit_char','store(element(out, left), digit_char','範囲の外','領域がちょうど埋まる時に、長さと等しい添字','m'),
('B05','S05','if (y == u64(0)) { break x; }','if (x == u64(0)) { break x; }','continue(y, x % y)','0割り','y が0で剰余を取る','m'),
('B06','S06','            release_heap(marks);\n','','Option<Primes>::Some(found)','漏れ','marks を解放しないまま正常な出口へ出る','m'),
('B07','S07','p@x * p@x + p@y * p@y <','p@x * p@x - p@y * p@y <','p@x * p@x - p@y * p@y','桁あふれ','y の方が大きい時に usize の差が負になる','m'),
('B08','S08','if (n == usize(0) || n > usize(1000000)) {','if (n > usize(1000000)) {','let first = read(element(values, usize(0)));','範囲の外','空の範囲の先頭を読む','m'),
('B09','S10','    release_heap(cells)\n','    unit\n','let Table { cells, rows, cols } = t;','漏れ','取り出した cells を解放しない','m'),
('B10','S11','if (i > usize(0) && i < len(staff)) {','if (i < len(staff)) {','element(staff, i - usize(1))','桁あふれ','i が0の時に usize の差が負になる','m'),
('B11','S12','merge(subspan(values, usize(0), half), subspan(values, half, rest), work);','merge(subspan(values, usize(0), half), subspan(values, half, n), work);','subspan(values, half, n)','範囲の外','half から n 個は残りの長さを超える','mr'),
('B12','S13','let after = middle + usize(1);','let after = middle + usize(2);','n - after','桁あふれ','middle が最後の時に usize の差が負になる','mr'),
('B13','S14','let end = if (key == i32(2147483647)) { len(values) } else { lower_bound(values, key + i32(1)) };','let end = lower_bound(values, key + i32(1));','key + i32(1)','桁あふれ','key が i32 の最大の時','m'),
('B14','S15','if (row < n) {','if (row <= n) {','store(element(cols, row), col);','範囲の外','row が n と等しい時に書く','mr'),
('B15','S16','if (x > usize(0)) { fill(grid, size, x - usize(1), y, area); } else { };','fill(grid, size, x - usize(1), y, area);','x - usize(1)','桁あふれ','x が0の時に usize の差が負になる','mr'),
('B16','S17','let size = if (next < i64(0)) { u64(i64(0) - next) } else { u64(next) };','let size = u64(next);','let size = u64(next);','桁あふれ','負の値を u64 へ変換する（値変換の範囲の外）','m'),
('B17','S18','if (n < usize(5)) {','if (n < usize(4)) {','size != n - usize(5)','桁あふれ','n が4の時に usize の差が負になる','m'),
('B18','S19','            finalize_domain(life);\n','            let late = loan_read(life) { |stable| read(ref_from_ptr(read, p, stable)) };\n            finalize_domain(life);\n','let late =','終わった後の使用','destroy の後に同じ p から借りる',''),
('B19','S20','                    deallocate(tail_memory, erase_slot<Node>(tail_empty));\n','                    let tail_again = erase_slot<Node>(tail_empty);\n                    deallocate(tail_memory, tail_again);\n                    deallocate(tail_memory, tail_again);\n','deallocate(tail_memory, tail_again);#2','二重の解放','同じ権限で二度 deallocate する',''),
('B20','S20','let kept = loan_read(life) { |stable| node_value(ref_from_ptr(read, head, stable)) };','let kept = loan_read(life) { |stable| node_value(ref_from_ptr(read, tail, stable)) };','ref_from_ptr(read, tail, stable)','終わった後の使用','解放した節点を指す tail から借りる',''),
('B21','S21','    let ready = if (used == len(array_span(l@data))) { grow(l) } else { true };\n    let items = array_span(l@data);\n','    let items = array_span(l@data);\n    let ready = if (used == len(array_span(l@data))) { grow(l) } else { true };\n','{ grow(l) }','入替えた後の古い範囲','items が live な間に grow が持ち主を替え、その後 items に書く','m'),
('B22','S22','    if (!reserve(t, end)) { return false; } else { };\n    let all = array_span(t@data);\n','    let all = array_span(t@data);\n    if (!reserve(t, end)) { return false; } else { };\n','reserve(t, end)','入替えた後の古い範囲','all が live な間に reserve が持ち主を替え、その後 all に書く','m'),
('B23','S22','release_heap(replace(t@data, bigger));','let old = replace(t@data, bigger);','let old = replace(t@data, bigger);','漏れ','返された前の持ち主を解放しない','m'),
('B24','S23','if (count > usize(0) && head < len(slots)) {','if (head < len(slots)) {','store(q@count, count - usize(1));','桁あふれ','空の時に usize の差が負になる','m'),
('B25','S24','            release_heap(stack);\n','            release_heap(stack);\n            release_heap(stack);\n','release_heap(stack);#2','二重の解放','同じ持ち主を二度解放する','m'),
('B26','S25','if (at < len(nodes) && above < usize(64)) {','if (above < usize(64)) {','let node = read(element(nodes, at));#2','範囲の外','子の無い印を添字に使う','mr'),
('B27','S26','if (b == i64(0)) { fail(EvalError::DivideByZero) } else { done(a / b) }','done(a / b)','done(a / b)','0割り','右の値が0の時に割る','mr'),
('B28','S27','None => { release_heap(b); release_heap(a); Option<Buffers>::None },','None => { release_heap(b); Option<Buffers>::None },','None => { release_heap(b); Option<Buffers>::None },','漏れ','三つ目の確保に失敗した時に a を解放しない','m'),
('B29','S28','        Delivery::Refused(p)\n','        end_parcel(p);\n        Delivery::Refused(p)\n','Delivery::Refused(p)','終わった後の使用','解放した荷物を呼んだ側へ返す','m'),
('B30','S29','if (n == usize(0) || n > usize(1000000000)) {','if (n > usize(1000000000)) {','total / i64(n)','0割り','長さ0の範囲で平均を取る',''),
('B31','S31','if (out < len(to) && usize(1) < len(to) - out) {','if (out < len(to) && usize(0) < len(to) - out) {','store(element(to, out + usize(1))','範囲の外','残りが1の時に2つ目を書く','m'),
('B32','S33','if (i >= usize(32) || has(s, i)) {','if (has(s, i)) {','u32(1) << i','範囲の外','shift の回数が32以上になる','m'),
('B33','S34','    if (credit < cost) { return u32(0); } else { };\n','','credit - cost','桁あふれ','足りない金額で買う時に u32 の差が負になる','m'),
('B34','L1','    if (amount > now) { return failure(LineError::Shortage); } else { };\n','','store(item@quantity, now - amount);','桁あふれ','在庫より多く出す時に u32 の差が負になる','mL'),
('B35','L1','            release_heap(order);\n','','listed && append_total_line(t, l)','漏れ','order を解放しないまま正常な出口へ出る','mL'),
('B36','L2','''        if (at >= len(text)) {
            let ignored = set_error(s, error_text());
            break Option<Slice>::None;
        } else { };
''','','let c = read(element(text, at));','範囲の外','閉じていない文字列で本文の終わりの先を読む','mrL'),
('B37','L3','if (b == i64(0)) { Result<i64,RunError>::Err(RunError::DivideByZero) } else { Result<i64,RunError>::Ok(a / b) }','Result<i64,RunError>::Ok(a / b)','Result<i64,RunError>::Ok(a / b)','0割り','右の値が0の時に割る','mrL'),
('B38','L4','''    if (!reserve_text(e, next_used)) { return false; } else { };
    let text = array_span(e@text);
''','''    let text = array_span(e@text);
    if (!reserve_text(e, next_used)) { return false; } else { };
''','reserve_text(e, next_used)','入替えた後の古い範囲','text が live な間に持ち主を替え、その後 text に書く','mL'),
('B39','L5','''            let answer = loan_write(s) { |w| search(g, w, from, to, out) };
            end_search(s);
''','''            end_search(s);
            let answer = loan_write(s) { |w| search(g, w, from, to, out) };
''','let answer = loan_write(s)','終わった後の使用','解放した作業領域を借りる','mrL'),
('B40','L6','if (out > len(to) || count > len(to) - out) { break false; }','if (out > len(to)) { break false; }','fill(subspan(to, out, count)','範囲の外','壊れた書庫の個数が残りの長さを超える','mL'),
]
rows=['番号\t元\t行\t種類\t操作\t説明\t何度も呼ぶ\t再帰\t大きい']
names={p.name.split('_')[0]:p for p in (R/'good').glob('*.nl')}
assert len(B)==40 and len({b[0] for b in B})==40
for n,src,a,b,mark,kind,why,tag in B:
    t=names[src].read_text(); assert t.count(a)==1,(n,t.count(a))
    u=t.replace(a,b)
    m,_,k=mark.partition('#'); k=int(k or 1)
    hits=[i+1 for i,l in enumerate(u.split('\n')) if m in l]
    assert len(hits)>=k,(n,hits)
    assert len(hits)==k or n in ('B06','B25'),(n,hits)
    (R/'bad'/f'{n}_{names[src].name}').write_text(u)
    rows.append('\t'.join([n,src,str(hits[k-1]),kind,m,why]+['○' if c in tag else '-' for c in 'mrL']))
(R/'expected').mkdir(exist_ok=True)
(R/'expected'/'bad.tsv').write_text('\n'.join(rows)+'\n')
