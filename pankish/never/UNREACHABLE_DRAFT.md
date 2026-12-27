# 仮の文：`unreachable`（来ないと宣言し、示せなければ断る）

**採用の文ではない。** 2026-12-27、オーナーの依頼（「ここには来ない」と宣言できる仕様）への案。節の番号は main `a5341244` の `docs/reference/NewLang_v0_spec.md`。コンパイラの実装は無い。

## 決めたこと

- 足す構文は1つだけ。`return` と同じ、ブロックを終える項目 `unreachable;`。
- 実行時に止める形は足さない。今ある `assert(false);` を前に置く。`assert(false); unreachable;`
- 値の条件だけなら、枝も新しい構文も要らない。`assert(start <= n);` が今も書ける。

## 本文

### 8.5 `unreachable`（新しい節）

`unreachable;` は、この位置に実行が来ないという宣言で、compiler がそれを確かめる。§19.1 のブロックを終える項目で、値も正常な続行も持たない。

- **受理。** この位置へ来る辺が無いことを、関数の定義だけから示せる時に受理する。示すとは、その辺で成り立つ事実（§§8.4、26、27、34.1、34.7）が同時には成り立たないと示すこととする。くり返しの中では、到達しうるすべての周回で示す。
- **拒否。** それ以外はすべて拒否し、次の3つの診断を区別する。
  1. **来る。** この位置へ来る実行があると示せた。
  2. **決まらない。** どちらも示せない。
  3. **打切り。** 解析の上限に達した。1 とも 2 とも報告しない。
- **`assert` に頼る宣言。** `assert(P)` の後の続行では、P の事実を使える。`assert(false); unreachable;` はこれにより受理し、実行時の扱いは §8.4 の `assert` のままとする。`contracts=check` では必ず止まり、`contracts=assume` で来れば NewLang UB である。compiler は、`assert` の事実を使った受理を、使わない受理と区別して記録する。
- **必ず来る位置。** 関数の入口から、`if`・`match` の腕、`&&`・`||` の後続項、くり返しの本体に入らず、先に関数を終える辺も無しに来る位置では、`assert` があっても拒否し、診断は「来る」とする。これより広い範囲で `assert` が必ず偽になると分かった時は、警告にとどめる。
- **呼出し。** 受理は呼出しの実引数で変えない。ある呼出しでだけ来ない位置は、示せたことにしない。
- **ほかの検査。** 来ないと示せた辺でも、`unreachable;` より前にある式の型、前提、権限の検査は省かない（§7.4）。
- **生成物。** `assert` に頼らずに受理した辺には、検査も分岐も残さなくてよい。

`if` の条件や `match` の腕が来ないと示せても、`unreachable;` が無ければ、それだけでは誤りにしない（§19.1）。

### ほかの節の変更

| 節 | 変更 |
| --- | --- |
| §19.1 | `block_item` に `unreachable_item := 'unreachable' ';'` を足す。セミコロンは必須で、末尾式ではない。この辺は、結果、可用性、memory の合流（§27.3）にも、関数の退出の検査（§18.8）にも加わらない。よって、残った持ち主の解放を求めない。非局所に抜けないので、貸出しと callable block の中でも使える。ただし、その本体の正常な辺をすべて無くす形は **Deferred** とする。 |
| §21.8 | 構造語に `unreachable` を足す。 |
| §27.4 | 「terminating arms」の例に `unreachable` を足す。 |
| §34.7 | 表に1行足す。v0 の解析の下限は、値の分かった `bool`、variant の分かった直和、同じ評価済みの符号なし整数どうしの比較と定数との比較の矛盾とする。足りない時の手段は `assert(false);`。 |

選ばないもの：`assume` でも止める形（§34.6 の「公開 trap」のまま **Deferred**）、理由の文字列、式としての `unreachable`、bottom 型、`assert(P)` が必ず偽の時の一般の拒否。

## 例

余りの場合分け。最後の枝は来ないと示せるので受理する。`3` を `4` に変えると、最後の枝が来うるので拒否される。今の書き方（`else { u8(30) }` や `else { u8(0) }`）では、どちらも黙って通る。

```newlang
fn pick(n: u8) -> u8 {
    let k = n % u8(3);
    if (k == u8(0)) { u8(10) } else {
        if (k == u8(1)) { u8(20) } else {
            if (k == u8(2)) { u8(30) } else { unreachable; }
        }
    }
}
```

`match`。結果が範囲や持ち主だと、今は `None` の腕に書く値が作れない。

```newlang
fn need(o: Option<span<read,u8>>) -> usize {
    let s = match o {
        None => { assert(false); unreachable; },
        Some(x) => { x },
    };
    len(s)
}
```

## 反例（すべて拒否）

```text
fn rest(n: usize, at: usize) -> usize {      // 決まらない。呼ぶ側が rest(5, 2) だけでも同じ
    if (at > n) { unreachable; } else { n - at }
}

fn todo() -> usize { assert(false); unreachable; }      // 必ず来る

fn stale(r: ref<write,u8>) -> u8 {           // 書いた後は、前に読んだ値の事実を使えない
    if (read(r) < u8(3)) {
        store(r, u8(9));
        if (read(r) > u8(5)) { unreachable; } else { u8(1) }
    } else { u8(0) }
}

fn inside(s: span<read,u8>, a: usize) -> u8 {      // 来ない辺の中でも、範囲の検査は残る
    if (a < usize(5)) {
        if (a > usize(9)) { let x = read(element(s, usize(7))); unreachable; } else { u8(1) }
    } else { u8(2) }
}
```

`rest` は `assert(at <= n); n - at` と書く。

## 審査で見てほしい所

1. `assert(false); unreachable;` の辺は、持ち主を解放しないまま受理される。check では止まるので漏れは見えないが、§8.4 の「assert は解放責務の履行の証拠にならない」と並べて矛盾が無いか。
2. 事実の矛盾で受理するので、事実の失効に漏れがあると、来る辺が「来ない」になる。今のコンパイラは、矛盾した事実を証明に使わない作りで、`unreachable` だけがこれを使う最初の所になる。
