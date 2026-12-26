Track: R

## 第14回の独立測定：結果

候補 `50f36df82aec8a2f4707e0ca8494dc44681b7c7d` を、固定した原本 `a84941a431cc3a7d68398c2fac3fc13a39e97c5f` で、1回で全部測りました。

**悪い例140本は、すべて狙った操作の所で拒否しました。見つかった穴は1つです。宣言とCのヘッダで、ポインタの指す先の符号だけが違う時、照合が止めません（BX03 b）。** 正しい例は101本のうち100本が期待どおりで、残る1本は、loopの中から利用者の直和を `return` する所で精度の拒否になりました（W01 b）。

| | 結果 |
| --- | --- |
| 正しい例 101本 | 期待どおり 100、CHECKで拒否 1 |
| 悪い例 140本（`main` 付き） | 見分けた 140、別の所で停止 0、証拠なし 0 |
| 悪い例 140本（`main` を空に） | 見分けた 140、別の所で停止 0、証拠なし 0 |
| 宣言とCのヘッダの食い違い 18本 | Cのコンパイルで停止 15、作る操作で停止 2、証拠なし 1 |
| 割れた組 | 正しい例 1/36（W01）、悪い例 0/51、ヘッダ 1/8（BX03） |
| CHECKが通りCで断った正しい例 | 0 |
| 検査の時間、受理 118本 | 中央値 2.6 ms、最長 69.5 ms（W03、83行） |
| 検査の時間、拒否 281本 | 中央値 1.2 ms、最長 3.7 ms（W01 b） |
| 仕様の読み違い・原本の誤り | 0 |
| 固定の後の仕様の2つの変更に当たる原本 | 0 |

正しい例の「期待どおり」は、値、確保と解放の回数、確保の失敗、重なりでの停止が、8つの条件すべてで合ったことです。条件は、`contracts=check` と `assume`、GCC 14.2 と Clang 18.1、ASan＋UBSan（-O1）と -O3 の組合せで、実行は計800回です。

## 狙いどおりでなかった2件

**BX03 b：符号だけ違う指す先を、照合が通す。** Pankの `ref<read,i32>` を、Cの `const uint32_t *` へ渡せました。§31.2 の「指す先の型」で許す食い違いは、`uint8_t` と `int8_t` を文字の型か `void` のポインタへ渡す時だけなので、止まるはずです。原因は、生成した `OUT_extern.c` の `#pragma GCC diagnostic ignored "-Wpointer-sign"` が、幅によらず効くことと見ています。

測定の後に、固定した原本とは別に追試しました。i16/u16、i32/u32、i64/u64 の両方向と `usize` から `int64_t` が、`ref` でも `span` でも、`read` でも `write` でも通りました。`-Wall -Wextra -Werror` を付けても同じです。幅の違う型（`u16` から `int32_t`）は止まりました。

**W01 b：loopの中から利用者の直和を `return` すると、`P14-LOOP-PRECISION` で拒否される。** 直和は持ち主を運ばない普通の `sum Place { At(usize), Missing, }` です。同じ仕事を長さの値で書いた W01 a は動きます。mainの `926f45d` でも同じ所で拒否になることを固定の前に見ていたので、この回の変更による後退ではありません。

## 読む時の注意

- 診断は140本とも手で読みました。理由の取り違えはありません。ただし、宣言の形の誤りのうち BD02、BD07 a〜c、BD10 b の文は「`:` が要る」「宣言の形でない」といった一般的なもので、何が許されないかは言いません。
- 判定は、形や位置そのものが悪い組（BD、BH18、BH20、BC12、BC13、BC15）では診断の種類を問わない、と固定の時に決めてあります。
- 検査の時間は、結果を出した後に、1本ずつ5回測った中央値です。1回目の測定は並列だったため使っていません。機械は4 CPUの共用の環境です。
- 測る道具は、候補のヘッダの渡し方と `OUT_extern.c` に合わせて4行変えました。原本、期待、判定の規則は変えていません。
- 私が書いた例で見つからなかった、という結果です。誤りが無いことの証明ではありません。

<details><summary>正しい例の全件</summary>

| 組 | 題材 | 変種ごとの結果 |
| --- | --- | --- |
| H01 | いつも消費する：直接・間の関数・早いreturn・Option・直和・積 | a OK、b OK、c OK、d OK、e OK、f OK |
| H02 | 成功した時だけ消費する：普通の終わりと早いreturn | a OK、b OK、c OK、d OK |
| H03 | 成功した時だけ消費する：その場の分解と、変数の経由 | a OK、b OK、c OK |
| H04 | 成功した時だけ消費する：直接と、間の関数 | a OK、b OK、c OK、d OK |
| H05 | 成功した時だけ消費する：Option・利用者の直和・積を運ぶ直和 | a OK、b OK、c OK、d OK |
| H06 | 新しい資源を返す：Option・直和・積・間の関数・早いreturn | a OK、b OK、c OK、d OK |
| H07 | 2つ目の確保が失敗した時に1つ目を片づける：入れ子・早いreturn・直和 | a OK、b OK、c OK |
| H08 | 借りるだけ：spanの仮引数・積のref・間の関数。呼んだ側の持ち主が残る | a OK、b OK、c OK |
| H09 | 合流：ifの結果・matchの結果・変数・早いreturnが、通った辺の持ち主を1つ運ぶ | a OK、b OK、c OK、d OK |
| H10 | 失敗で戻った持ち主で、もう一度試す：入れ子・変数・Option | a OK、b OK、c OK |
| H11 | variantごとに要素型の違う持ち主。payloadの無いvariantも消費する | a OK、b OK |
| H12 | 持ち主2つの積を直和で返し、名前を変えて受け、作り直す | a OK、b OK |
| H13 | 移転の後も長さの事実が残る（§26.26a「事実」）：変数・Option・直和 | a OK、b OK、c OK |
| C01 | 数の値渡しと結果。全部の型。unitの結果と引数0個 | a OK、b OK |
| C02 | refで渡した所の値。Cが書かなければ前の値 | a OK、b OK、c OK、d OK |
| C03 | 渡していない所と、readで渡した所の値の事実が残る（割る数に使う） | a OK、b OK、c OK、d OK |
| C04 | Optionの範囲：無い・長さ0・値あり | a OK、b OK、c OK、d OK |
| C05 | 順番と回数：結果を使わない呼出しも消えず、同じ呼出しは別の値 | a OK、b OK、c OK |
| C06 | Cの結果を、範囲を確かめてから添字に使う | a OK、b OK、c OK |
| C07 | 中を見ないCの型と、別の綴り。組込みの名前と同じCの名前、二重の宣言、弱化 | a OK、b OK、c OK、d OK |
| C08 | 固定Arrayのrefと、同じ範囲のspan | a OK、b OK、c OK |
| C09 | 部分範囲を渡す：範囲の外の値は変わらない | a OK、b OK |
| C10 | 重なりは始める前に停止。端が接する・長さ0は動く | a OK、b OK、c OK |
| C14 | 長さ0かもしれない同じ範囲を2回渡す：断らず、呼ぶ直前に確かめる | a OK、b OK、c OK |
| C11 | Cの型のrefを2つ：readどうしは同じ物でよい、writeを含むなら停止 | a OK、b OK |
| C12 | bool・byte・mNの範囲 | a OK、b OK |
| C13 | 条件の中の呼出し：短絡で届いた時だけ1回 | a OK、b OK、c OK |
| M01 | 取り出した持ち主をCに貸し、戻してから返す | a OK、b OK、c OK |
| M02 | Cが失敗を返したら、持ち主を失敗の側で返す | a OK、b OK |
| M03 | 2つの持ち主をCに同時に貸し、1つを解放し1つを返す | a OK、b OK |
| W01 | 設定の1行を分け、値の写しを確保してCの登録表へ入れる（見つからない時を、長さの値／直和で表す） | a OK、b CHECKで拒否（9行、P14-LOOP-PRECISION） |
| W02 | フレームを作って送る。混んでいたら同じ物を2回までやり直す | a OK |
| W03 | 伸びるバッファ：伸ばせなければ元のバッファをそのまま返す | a OK |
| W04 | 標本を写して並べ替え、中央値と範囲をCの記録口へ渡す | a OK |
| W05 | ランレングス圧縮：長さを数え、ちょうどの大きさを確保し、書いて、Cの出力口へ | a OK |
| W06 | Cの読取り口から見出しと本体を読む。途中で失敗したら片づけて理由を返す | a OK |

</details>

<details><summary>悪い例の全件</summary>

| 組 | 題材 | 変種：診断（かっこは指した行）。全部「見分けた」で、`main` を空にしても同じ |
| --- | --- | --- |
| BH01 | 失敗の腕で、戻った持ち主を片づけない | a P5-SCOPE-OBLIGATION(14)、b P5-SCOPE-OBLIGATION(12)、c P5-SCOPE-OBLIGATION(14)、d P5-SCOPE-OBLIGATION(15) |
| BH02 | 持ち主のpayloadを _ で捨てる | a P6-PAYLOAD-DISCARD(12)、b P6-PAYLOAD-DISCARD(11)、c P6-PAYLOAD-DISCARD(12) |
| BH03 | 結果の直和そのものを捨てる | a P5-DISCARDABLE-REQUIRED(10)、b P5-DISCARDABLE-REQUIRED(8)、c P5-SCOPE-OBLIGATION(12)、d P5-SCOPE-OBLIGATION(9) |
| BH04 | 空のvariantと分かっている直和を捨てる | a P5-SCOPE-OBLIGATION(5)、b P5-SCOPE-OBLIGATION(4)、c P5-DISCARDABLE-REQUIRED(2) |
| BH05 | 渡した後の持ち主を解放する（二重解放） | a P3-USE-AFTER-CONSUME(12)、b P3-USE-AFTER-CONSUME(10)、c P3-USE-AFTER-CONSUME(19) |
| BH06 | 直和へ入れた後に、元の名前を使う | a P3-USE-AFTER-CONSUME(4)、b P3-USE-AFTER-CONSUME(3) |
| BH07 | 同じ持ち主を2か所へ入れる | a P3-USE-AFTER-CONSUME(10)、b P3-USE-AFTER-CONSUME(3) |
| BH08 | 同じ直和を2回分解する | a P3-USE-AFTER-CONSUME(21)、b P3-USE-AFTER-CONSUME(16) |
| BH09 | 片方の辺だけで消費して合流する | a P6-AVAILABILITY-JOIN(4)、b P6-AVAILABILITY-JOIN(10)、c P6-AVAILABILITY-JOIN(5) |
| BH10 | 早いreturnの辺で、残った持ち主を忘れる | a P5-SCOPE-OBLIGATION(4)、b P6-AVAILABILITY-JOIN(4)、c P5-SCOPE-OBLIGATION(17) |
| BH11 | 2つの持ち主の片方だけ解放する | a P5-SCOPE-OBLIGATION(16)、b P5-SCOPE-OBLIGATION(9) |
| BH12 | 貸している間に解放する・移す | a P3-REF-CONFLICT(4)、b P3-REF-CONFLICT(3) |
| BH13 | 新しい資源の「無い」側で、持ち主を使う | a P3-UNKNOWN-BINDING(5)、b HEAP-ARRAY-REQUIRED(11) |
| BH14 | 腕が足りない | a P6-EXHAUSTIVENESS(10)、b P6-EXHAUSTIVENESS(8) |
| BH15 | 要素型の違う持ち主を入れる | a P6-PAYLOAD-TYPE(3)、b P6-PAYLOAD-TYPE(2) |
| BH16 | 合流の後、片方の辺でだけ成り立つ長さを使う | a SPAN-ELEMENT-BOUNDS(8)、b SPAN-ELEMENT-BOUNDS(15) |
| BH17 | 繰返しの中で、外の持ち主を渡す | a P14-CONTINUE-AVAILABILITY(16)、b P14-CONTINUE-AVAILABILITY(14) |
| BH18 | 借りた範囲を、直和で外へ出す | a SPAN-TYPE-POSITION(1)、b SPAN-TYPE-POSITION(1) |
| BH19 | 借りるだけの関数の中で、持ち主を解放する | a HEAP-ARRAY-REQUIRED(3)、b HEAP-ARRAY-REQUIRED(2) |
| BH20 | この版で選ばない位置（貸出し・loopの引数）に、持ち主を運ぶ直和を使う | a HEAP-ARRAY-TARGET(4)、b HEAP-ARRAY-TARGET(3)、c HEAP-ARRAY-LOOP-PARAMETER(2) |
| BC01 | writeで渡した範囲の、前の値の事実を使う（割る数） | a INTEGER-ARITHMETIC-PRECISION(8)、b INTEGER-ARITHMETIC-PRECISION(9)、c INTEGER-ARITHMETIC-PRECISION(9)、d INTEGER-ARITHMETIC-PRECISION(8) |
| BC02 | refで渡した局所の、前の値の事実を使う | a INTEGER-ARITHMETIC-PRECISION(5)、b INTEGER-ARITHMETIC-PRECISION(7)、c INTEGER-ARITHMETIC-PRECISION(6) |
| BC03 | Cの結果を、確かめずに添字に使う | a SPAN-ELEMENT-BOUNDS(3)、b SPAN-ELEMENT-BOUNDS(4)、c SPAN-ELEMENT-BOUNDS(5) |
| BC04 | Cの結果の確かめ方が1つずれている | a SPAN-ELEMENT-BOUNDS(4)、b SPAN-ELEMENT-BOUNDS(5) |
| BC05 | 確かめた結果と、使う結果が別の呼出し | a SPAN-ELEMENT-BOUNDS(3)、b SPAN-ELEMENT-BOUNDS(5) |
| BC06 | Cが返した個数を、部分範囲の長さに使う | a SPAN-SUBSPAN-BOUNDS(5)、b SPAN-SUBSPAN-BOUNDS(6) |
| BC07 | Cの結果の算術が、桁あふれしうる | a INTEGER-ARITHMETIC-PRECISION(2)、b INTEGER-ARITHMETIC-PRECISION(4)、c NUMERIC-CONVERSION-PRECISION(4) |
| BC08 | 重なると分かる2つを渡す | a EXTERN-OVERLAP(5)、b EXTERN-OVERLAP(7)、d EXTERN-OVERLAP(7)、c EXTERN-OVERLAP(4) |
| BC09 | readで借りた物を、writeの所へ渡す | a P3-TYPE-MISMATCH(2)、b P3-TYPE-MISMATCH(4)、c P3-TYPE-MISMATCH(3) |
| BC10 | 引数の型・個数が宣言と違う | a P3-ARITY(2)、b P3-TYPE-MISMATCH(2)、c P3-TYPE-MISMATCH(4) |
| BC11 | 持ち主そのものをCへ渡す | a P3-TYPE-MISMATCH(3)、b P3-TYPE-MISMATCH(3) |
| BC12 | 中を見ない型の中を見る・貸す・置き換える | a EXTERN-TYPE-USE(4)、b EXTERN-TYPE-USE(4)、c FIELD-UNKNOWN(4)、d EXTERN-TYPE-USE(4) |
| BC13 | 中を見ない型を、refの仮引数でない所に使う | a EXTERN-TYPE-POSITION(3)、b EXTERN-TYPE-POSITION(3)、c EXTERN-TYPE-POSITION(3)、d EXTERN-TYPE-POSITION(3)、e EXTERN-TYPE-POSITION(3) |
| BC14 | 名前の違うCの型を取り違える | a P3-TYPE-MISMATCH(4)、b P3-TYPE-MISMATCH(4) |
| BC15 | assertの条件に、Cの関数の呼出しを書く | a ASSERT-CONDITION-PROFILE(3)、b ASSERT-CONDITION-PROFILE(3) |
| BC16 | unitの結果を値に使う | a P8-BODY-RESULT(2)、b P8-BODY-RESULT(2) |
| BD01 | uncheckedの無い宣言・本体のある宣言・genericの宣言 | a EXTERN-UNCHECKED(1)、b EXTERN-BODY(1)、c P11-GENERIC-DECLARATION(1) |
| BD02 | export(c)との併用・nonnullやcstrの印 | a P11-DECLARATION(1)、b P11-PARAMETER-COLON(1)、c P11-PARAMETER-COLON(1) |
| BD03 | 表に無い仮引数の型 | a EXTERN-PARAMETER(1)、b EXTERN-PARAMETER(1)、c EXTERN-PARAMETER(1)、d EXTERN-PARAMETER(1)、e OPTION-TYPE-PROFILE(1) |
| BD04 | 表に無い結果の型 | a EXTERN-RESULT(1)、b EXTERN-RESULT(1)、c EXTERN-RESULT(1)、d EXTERN-RESULT(1) |
| BD05 | 積を渡す・積の範囲を渡す | a EXTERN-PARAMETER(2)、b EXTERN-PARAMETER(2) |
| BD06 | Cの側の綴りに使えない名前 | a EXTERN-NAME(1)、b EXTERN-NAME(1)、c EXTERN-NAME(1)、d EXTERN-NAME(1)、e EXTERN-NAME(1) |
| BD07 | 綴りが、Cの識別子1つでない | a EXTERN-DECLARATION(1)、b EXTERN-DECLARATION(1)、c EXTERN-DECLARATION(1)、d EXTERN-NAME(1) |
| BD08 | 同じ名前の二度の導入 | a P11-DUPLICATE-FUNCTION(2)、b P11-DUPLICATE-FUNCTION(2)、c AVS-DECL-REGISTRATION(2) |
| BD09 | 同じunitのexport(c)の名前を、Cの側の綴りにする | a EXTERN-NAME(2)、b EXTERN-NAME(1) |
| BD10 | 宣言していない型・typeに付けたunchecked・空の綴り | a P3-UNKNOWN-TYPE(1)、b P11-DECLARATION(1)、c EXTERN-NAME(1) |
| BM01 | Cに貸して失敗したら、持ち主を忘れて返す | a P5-SCOPE-OBLIGATION(4)、b P6-AVAILABILITY-JOIN(5) |
| BM02 | 取り出した持ち主を、Cに貸している間に返す・解放する | a P3-REF-CONFLICT(9)、b P3-REF-CONFLICT(10) |
| BM03 | 解放した後でCに貸す | a P3-USE-AFTER-CONSUME(7)、b P3-USE-AFTER-CONSUME(11) |
| BM04 | 取り出した持ち主に入れた値の事実を、Cに貸した後も使う | a INTEGER-ARITHMETIC-PRECISION(11)、b INTEGER-ARITHMETIC-PRECISION(13) |
| BM05 | Cが返した個数を信じて、取り出した持ち主を読む | a SPAN-ELEMENT-BOUNDS(9)、b SPAN-ELEMENT-BOUNDS(15) |

</details>

<details><summary>ヘッダの食い違いの全件</summary>

| 組 | 題材 | 変種ごとの結果 |
| --- | --- | --- |
| BX01 | 引数の個数が違う | a Cのコンパイルで停止、b Cのコンパイルで停止 |
| BX02 | Cの側でconstでない | a Cのコンパイルで停止、b Cのコンパイルで停止 |
| BX03 | 指す先の型が違う | a Cのコンパイルで停止、b **証拠なし（GCCもClangも通した）**、c Cのコンパイルで停止 |
| BX04 | 値が変わりうる整数の変換（引数） | a Cのコンパイルで停止、b Cのコンパイルで停止、c Cのコンパイルで停止 |
| BX05 | 値が変わりうる整数の変換（結果） | a Cのコンパイルで停止、b Cのコンパイルで停止 |
| BX06 | unitと宣言した関数が値を返す・逆 | a Cのコンパイルで停止、b Cのコンパイルで停止 |
| BX07 | 仮引数の型を書いていない宣言・宣言が無い | a Cのコンパイルで停止、b Cのコンパイルで停止 |
| BX08 | ヘッダを指定しない（作る操作が断る） | a 生成で停止、b 生成で停止 |

</details>

---
_Generated by [Claude Code](https://claude.ai/code)_
