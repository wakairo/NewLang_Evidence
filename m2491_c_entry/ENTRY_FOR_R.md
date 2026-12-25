# C から Pank を呼ぶ入口

次の文と、Pank Minus 0.7 の仕様書だけを読む。§の番号は仕様書の節を指す。仕様書の本文がこの文と違う時は、この文が優先する。

## 31.1 C から Pank を呼ぶ入口

普通の非 generic 関数の宣言に `export(c)` を付けると、同じプログラムの C のコードから、その関数を C の関数として呼べる。

```text
exported_function_decl :=
    'export' '(' 'c' ')' 'fn' function_name '(' [export_parameter (',' export_parameter)*] ')'
        '->' result_type lexical_block

export_parameter :=
    ['nonnull'] ['cstr'] parameter_name ':' parameter_type
```

`export` は宣言の先頭で直後に `(` が続く時だけ、`nonnull` と `cstr` は仮引数の名前の前に置かれた時だけ、この意味を持つ。どれも名前として予約しない。直後に `:` が来る綴りは、仮引数の名前である。

Pank の中からは、`export(c)` の無い関数と同じように呼べる。印と、以下の境目の確認は、Pank の中の呼出しには関係しない。

### C の形

C の関数名は、Pank の関数名と同じ綴りとする。C の仮引数は、Pank の仮引数の順に、次の表のとおり並べる。C の仮引数の名前は Pank と同じとし、`span` の個数には、その名前に `_len` を付ける。C の形は宣言の名前、仮引数の名前、型と印、結果の型だけで決まり、本体には依存しない。

| Pank の仮引数 | C の仮引数 | 入口で `NULL` が来た時 |
| --- | --- | --- |
| `x: V` | `V` に対応する C の型の値1つ | — |
| `x: Option<V>` | `const V *` | `None`。`NULL` でなければ、入口で1回読んだ値の `Some` |
| `nonnull r: ref<read,V>` | `const V *` | 停止 |
| `nonnull r: ref<write,V>` | `V *` | 停止 |
| `nonnull r: ref<read,Array<V,N>>` | `const V *`。先頭の要素を指す | 停止 |
| `nonnull r: ref<write,Array<V,N>>` | `V *`。先頭の要素を指す | 停止 |
| `s: Option<span<read,V>>` | `const V *`、`size_t` の2つ | 長さによらず `None` |
| `s: Option<span<write,V>>` | `V *`、`size_t` の2つ | 長さによらず `None` |
| `nonnull s: span<read,V>` | `const V *`、`size_t` の2つ | 停止。長さが0でも同じ |
| `nonnull s: span<write,V>` | `V *`、`size_t` の2つ | 停止。長さが0でも同じ |
| `cstr s: Option<span<read,u8>>` | `const char *` | `None` |
| `nonnull cstr s: span<read,u8>` | `const char *` | 停止 |

`V` は、固定幅の数値型、`usize`、`bool`、`byte` のどれかとする。C の型は、`iN` が `intN_t`、`uN` と `mN` が `uintN_t`、`usize` が `size_t`、`bool` が `bool`、`byte` が `uint8_t` である。`N` は1以上とする。

結果の型は `V` 又は `unit` とする。`unit` は C の `void` になる。

表の `ref<mode,V>` と `ref<mode,Array<V,N>>` は、`export(c)` の無い普通の非 generic 関数の仮引数にも使える。

表に無い型と印の組合せは、宣言の位置で拒否する。特に、印の無い `ref<…>` と `span<…>` は拒否する。ポインタが `NULL` でないことは、作者が `nonnull` と書いた時だけ前提になる。

### 範囲の値

- **長さ。** `size_t` の引数は、バイト数ではなく要素の個数である。`span` の `len` はこの個数になる。
- **長さ0。** `NULL` でない番地と0の組は、長さ0の `span` になる。`Option` では `Some` であり、`None` とは別の値である。この番地の先は読み書きしない。
- **C の文字列。** `cstr` は、最初の値0の `char` の手前までを `span` とする。長さに終わりの0を含めない。先頭が0なら長さ0の `span` になる。`NULL` かどうかを、文字を読む前に決める。

### 境目の確認

次のどれかが成り立つ呼出しは、診断 trap で停止する。停止する時は、本体を始めず、引数の指す領域に何も書かない。

1. `nonnull` の引数が `NULL` である。
2. `NULL` でない範囲の大きさ（個数と要素の大きさの、数学上の積）が、target の `PTRDIFF_MAX` を超える。
3. `NULL` でない範囲の先頭の番地に大きさを足すと、target の番地の上限を超える。
4. 二つの引数の範囲が1バイト以上重なり、少なくとも一方が `write` である。ただし、両方が同じ要素型の `span` である時を除く。
5. 長さ0でない範囲の先頭の番地が、要素の型の、target の alignment に合わない。

どれも、桁あふれで結果が変わらないように判定する。2、3、5 は、`Option<V>` の `NULL` でない引数にも、`V` 一つの範囲として適用する。

4 の範囲は、`span` と `cstr` ではその全要素、`ref` では指す値の全体とする。長さ0の範囲は何とも重ならず、端が接するだけの二つの範囲も重ならない。`None` になる引数は範囲を持たない。`Option<V>` の引数は、確認の後、本体の前に値を読み終えるので、4 の対象にしない。除いた組、つまり同じ要素型の二つの `span` は重なってよく、§25.11 の規則に従う。

診断は、関数、引数、上のどの番号かを示す。二つ以上が成り立つ時に、どれを示すかは定めない。

この確認は §8.4 の `assert` ではなく、`contracts=assume` でも省略しない。

### C の側の約束

次は境目で確かめられない。呼ぶ側の C がすべて守る。

1. 範囲の全体が、要素の型で読める、生きた、初期化済みの領域である。`write` では書込みもできる。`bool` の要素は0か1である。`Option<V>` の `NULL` でない引数でも同じとする。
2. `cstr` の引数は、終わりの0まで読める。
3. 呼出しの間、ほかのスレッドや signal handler が、その領域を解放せず、書き換えない。`write` の領域は、読みもしない。
4. 同じ記憶を、別の番地の二つの引数として渡さない。
5. 生成されたヘッダの宣言を通し、その仮引数の型のポインタで呼ぶ。型の違うポインタの警告を、キャストで消さない。

約束に反する呼出しは未定義動作とし、Pank の保証に含めない。約束を守った呼出しについては、普通の Pank の関数と同じ保証が成り立つ。§20.4 の普通の関数の責任は、この入口でも変わらない。`export(c)` の関数は、上の約束のほかに、呼ぶ側だけが知る条件を前提にできない。

### 本体から見た引数

境目から得た `ref` と `span` は、呼出しの間だけ有効な借りた範囲である。持ち主、`BackingRegion` の権利、解放の責務は渡らない。§§11、25.11 の、結果や保存位置へ出せない規則がそのまま適用される。

`export(c)` の関数は、Pank の中に呼出しが無くても、境目の確認を通るすべての引数について検査する。`cstr` の範囲に値0の要素が無いことは、本体の検査に使わない。ある呼出し元の事実を使わなければ成り立たない本体や、許される重なりのどれかで成り立たない本体は拒否する。

### 名前と生成物

`export(c)` の関数を一つ以上持つ unit から、C のプログラムに組み込む成果物と、そのヘッダを作れる。この成果物に `main` は要らない。`main` があれば普通の関数として検査するが、プログラムの入口にはせず、外から呼べる名前にもしない。`export(c)` の関数が無い unit から、この成果物を作ることは拒否する。

この成果物で、外から見える名前は `export(c)` の関数だけとする。次の名前の関数に `export(c)` を付けることは拒否する。

- `main`
- C17 又は C23 の予約語
- `_` で始まる名前と、`nl_` で始まる名前
- C17 の標準ライブラリが定める関数、object、型、macro の名前

仮引数の名前が C17 若しくは C23 の予約語又は C17 の標準ライブラリの macro の名前である宣言、及び、`_len` を付けた名前が別の仮引数と重なる宣言も拒否する。

それ以外の C の関数やほかのライブラリとの名前の重なりは、作者が避ける。ヘッダにも、対象の環境の関数と同じ名前を避けることを示す。

ヘッダは、関数ごとに、C の宣言、引数と Pank の仮引数の対応、`NULL` の扱い、境目で確かめること、C の側の約束を示す。

別々に作った成果物は、それぞれ別の unit であり、互いを C のコードとして扱う。

### この版で選ばないもの

積、直和、`HeapArray`、`ptr`、§25.11 が許すほかの要素型、入れ子の固定 Array、`NULL` のありうる `ref<write,…>`、`Option` の結果、Pank の名前と異なる C の名前、Pank から C の関数を呼ぶこと、C 以外の言語の入口は **Deferred** とする。

### 例

```newlang
export(c) fn cfg_value_kind(cstr value: Option<span<read,u8>>) -> u8 {
    match value {
        None => { u8(0) },
        Some(text) => { if (len(text) == usize(0)) { u8(1) } else { u8(2) } },
    }
}

export(c) fn cfg_find(nonnull text: span<read,u8>, x: u8, nonnull out: ref<write,usize>) -> bool {
    store(out, usize(0));
    loop (i = usize(0)) {
        if (i < len(text)) {
            if (read(element(text, i)) == x) { store(out, i); return true; } else { continue(i + usize(1)); }
        } else { return false; }
    }
}
```

```c
uint8_t cfg_value_kind(const char *value);
bool cfg_find(const uint8_t *text, size_t text_len, uint8_t x, size_t *out);
```

`cfg_value_kind(NULL)` は0、`cfg_value_kind("")` は1を返す。`cfg_find(NULL, 0, 1, &n)` は停止する。`out` が `text` の範囲の中を指す呼出しも停止する。
