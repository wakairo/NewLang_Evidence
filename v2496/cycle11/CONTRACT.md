# zlib 1.3.2 `inflateGetDictionary`（z32）と `bi_flush`（z39）の契約と、数え方

Track P の `HeapArray` の候補（#2507）が出る前に固定する（2026-12-25）。元は `inflate.c` 1167〜1185行と `trees.c` 163〜176行。使う形は #2507 の「入れるもの」だけ。

| 場所 | 中身 |
| --- | --- |
| `make.py` | ソースを作る。`target/` が判定に使う形、`today/` は本体の書き方を確かめるための代役 |
| `z32/target/ok.nl`、`z39/target/ok.nl` | 数える対象。関数、試験、`main` |
| `z32/target/*.nl`、`z39/target/*.nl`（`ok` 以外） | 入れる誤り。1つの file に1つ |
| `make_c.py` | 同じ誤りを、zlib の文字のままの本体に入れる |

`target/` は今の main では通らない（`HeapArray` が無い）。`today/` は、`struct` の中のバッファだけを別の引数に出したもので、**原形とは数えない**。

## 契約

```newlang
struct Inflate { mode: u32, whave: u32, wnext: u32, window: HeapArray<u8> }
fn get_dictionary(st: ref<read,Inflate>, dictionary: Option<span<write,u8>>, length: Option<span<write,u32>>) -> i32

struct Deflate { bi_valid: i32, bi_buf: u16, pending: usize, pending_buf: HeapArray<u8> }
fn bi_flush(s: ref<write,Deflate>) -> unit
```

`struct` には、その関数が触る field だけを置く。残りの field は判定に関係しない。

**z32**

| 場合 | C | Pank |
| --- | --- | --- |
| 正しい状態 | 古い順に写し、長さを書いて0 | 同じ |
| `dictionary` が `NULL` | 長さだけ書いて0 | `None` で同じ |
| `dictLength` が `NULL` | 長さは書かない | `None` で同じ |
| `mode` が範囲の外 | -2。何も書かない | 同じ |
| 窓がまだ無い（`window` が `NULL`、`whave` が0） | 0、長さ0 | 長さ0の `HeapArray` で同じ |
| `dictionary` が `whave` より短い | **未定義**（説明書は「十分な広さが要る。32768あれば足りる」） | -5。何も書かない |
| `wnext > whave`、`whave >` 窓の長さ | **未定義**（起きない前提） | -2。何も書かない |

`inflateStateCheck` のうち、`strm` と `state` が `NULL` でないことは `ref` で決まる。確保用の関数ポインタと、`strm` への戻りのポインタの確認は、対象の `struct` に無いので写さない。

**z39**

| 場合 | C | Pank |
| --- | --- | --- |
| `bi_valid` が16 | 下位、上位の順に2byte。残りは0 | 同じ |
| 8〜15 | 1byte。残りを8bit下げる | 同じ |
| 7以下 | 何もしない | 同じ |
| `pending_buf` に空きが無い | **未定義**（注記は「空きがあること」） | `assert` で止まる。範囲の外には書かない |

`assert` にしたのは、`bi_flush` に失敗を返す道が無いから。黙って捨てると、圧縮したデータが壊れたことに気づけない。2byteのうち1つ目だけ書いてから止まることはある。

## 「書けた」と数える条件（関数ごとに、全部）

1. `target/ok.nl` が、1文字も変えずに native まで通り、`assert` が全部成り立つ。止まったら、書き方は全部で3通りまで。最初の停止も残す。書き直しても、上の契約と `struct` の中の `HeapArray` は変えない。
2. zlib の本体と答えが全部同じ。z32 は窓の長さ0〜16の、正しい `whave`、`wnext` の全部と、`dictionary` の長さ `whave`、`whave + 1`、`None`、それに窓32768の数点。z39 は `bi_valid` 0〜16 と `bi_buf` の全部。
3. 窓やバッファの長さが、実行時の値でも通る。決まった長さだけなら数えない。
4. 今まで書けた8つが減らない。減ったら、増えた数と並べて書く。

速さ、行数、誤りを止めた数は、ここに入れない。下の判定で書く。

## 入れる誤り

予想は、Pankが断るか（P）、普通のC（`gcc-14 -O2 -Wall -Wextra`）が何か言うか（C）。

| z32 | 誤り | P | C |
| --- | --- | --- | --- |
| `short_dictionary` | 出力の広さを確かめない | 断る | 黙る |
| `wrap_underflow` | `wnext > whave` を確かめずに引く | 断る | 黙る |
| `have_past_window` | `whave` が窓より長いことを確かめない | 断る | 黙る |
| `whole_from_next` | 1回目に `whave` 個を写す | 断る | 黙る |
| `second_at_have` | 2回目の行き先を `whave` にする | 断る | 黙る |
| `none_missing` | `NULL` の場合を書き忘れる | 断る | 黙る |
| `copy_off_by_one` | 写しの `<` を `<=` にする | 断る | 黙る |
| `swapped_parts` | 2つの部分の行き先を入れ替える | **通る**（論理の誤り。試験で分かる） | 黙る |
| `own_leak` | 窓を解放し忘れる | 断る | 黙る |
| `own_double_release` | 2回解放する | 断る | 言う |
| `own_use_after_release` | 解放した後に使う | 断る | 1つの file なら言う |

| z39 | 誤り | P | C |
| --- | --- | --- | --- |
| `room_unchecked` | 空きを確かめずに書く | 断る | 黙る |
| `room_off_by_one` | `<` を `<=` にする | 断る | 黙る |
| `short_checked_once` | 2byte書くのに1byte分だけ確かめる | 断る | 黙る |
| `pending_not_advanced` | 位置を進め忘れる | **通る** | 黙る |
| `flush_too_early` | 8bitたまる前に書く | **通る** | 黙る |
| `high_byte_first` | 2byteの順を逆にする | **通る** | 黙る |

- 「断る」は、誤りの場所を指す理由で断った時だけ数える。`ok.nl` が通らない版で断られても、数えない。
- `short_dictionary`、`wrap_underflow`、`have_past_window`、`room_unchecked` は、元のCが確かめていない所。Cの側は、本体は元のままで、壊れた入力を渡す。**zlib の欠陥という意味ではない。** zlib は呼ぶ側との約束にしている。
- 後から誤りを足した時は、「後から」と書いて分ける。

## 判定

規則は `../../v2478/recheck/RULES.md` のまま。2つの関数をそれぞれ1行として、改善、得失あり、同じ、悪化のどれかを付ける。

**行数**は、`../../v2478/recheck/` と同じ数え方（空行、注釈、`main` を除く）で、線はCの1.5倍。写しは呼び先とする（C裁定、#2496 issuecomment-8056387255）。

| | C | Pankの本体 | 倍 | 補助も写しも全部含めた数 |
| --- | --- | --- | --- | --- |
| z32 | 15 | 22 | 1.47 | 36（`state_ok` 4、写し10） |
| z39 | 11（マクロ込み16） | 15 | 1.36 | 27（マクロ込みのCの1.69倍） |

- `copy_into` は、どの関数にも合わせていない。`state_ok` は `inflateStateCheck`、`put_byte` と `put_short` は zlib の同じ名前のマクロにあたり、どれもCでは多くの関数から呼ばれ、Cの15行と11行にも入っていない。だから呼び先とする。**z39 は、補助を含めると線を越える。** 両方の数を必ず並べる。
- `struct` の宣言はどちらにも数えない。

**速さ**は、gcc-14 と clang の `-O2` と `-O3`、線は1.2倍。
- z32：窓256、4,096、32,768 で、`wnext` が0、半分、全部の3通り。Cは `memcpy`。
- z39：`bi_valid` が 0、8、16 を混ぜた4,096回を1組にして測る。1回ずつは測らない（数nsなので、CPUで順位が入れ替わる）。
- どれか1つでも1.2倍を越えたら、越えたと書く。都合のよい長さだけを選ばない。

**メモリ**は、`HeapArray` が（番地、長さ）を持つので、zlib が別に持つ長さ（`wsize`、`pending_buf_size`）と同じかを見る。

## 予想（測る前）

- 書ける数は 8 → 10。
- z32 は「改善」に五分五分より少し下。負けるなら速さ（1つずつ写す `loop` が、短い長さで `memcpy` に届かない）。
- z39 は「得失あり」。範囲の誤りは止めるが、補助を含めた行数と、書くたびの確認が残る。
