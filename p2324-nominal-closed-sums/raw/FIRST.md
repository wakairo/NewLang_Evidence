## P FIRST · 編集前固定

無変更 main `86776fac35ad32b7fcdbdee46398dcd1dd10ad19` の Release CLI。独自対照22本で通常 CHECK・stdout C17・named C17 を実行。名義 sum を含む21本の最初の拒否は SOURCE parse `P11-DECLARATION`、終了3、stdout 0 B。先頭が関数または struct の例は最初の `sum` で停止。宣言・型・owned・C17 の後段は未到達。通常関数だけの入口なし対照は定義登録の後、合成 `main()` の CHECK `P3-UNKNOWN-CALLEE`。全22本で既存 named 出力の bytes・inode・mtime を保持しました。raw 集計 SHA-256 `fb42934bb70870ea630f412167ee1e71b255a49dfdde6e483f07694a4b5a9419`。

合格 oracle は、下記 transport の caller 実値 `71,71,83,23,89,41,39,103,101,9`。Fresh/Cached は同じ usize の 71 を運び異なるタグで分岐。payload の呼出しは 71 が2回、observe は Fresh/Fresh/Cached/Empty/Nested/Optional/Optional の順、Detail と Option は実内側タグで選択。1個の payloadless 形、入口なしの CHECK 成功／実行発行不可、前方参照、タグ網羅・payload・名義・未使用型宣言の負例を個別に確定。§26.1 の Reading/Sample 原文と末尾に `process(sample(u8(2))) == u8(2)` の unit harness を足したものを別々に固定。後者の仕様 oracle は旧値2。積 payload と borrowed match/replace の到達は今回の scalar/closed Copy sum と別に計測します。

設計は、unit 内の名義 identity を先に予約し、payload DAG を完結してから署名・本体を検査する。既存 Option/Result の identity を保って、完結した variant metadata と型 layout を共有。真正 owned の実 tag／実 payload に沿って構築・コピー・dispatch を行い、失敗時は source unit と出力を公開しない。重点検査は p6・#2322 Option・Result・P791、型登録／layout／普通の call と発行、OOM/rollback/no-clobber、strict GCC/Clang O0/O2 と変更責務の sanitizer。

<details><summary>固定入力と oracle の SHA-256</summary>

```
754e886dd36e96daacda0a9ef58b6f0ba7dad1b982282257f4ac0b92a64174f9  absent-payload.nl
835ebdbb0907faa5d3f4672c6be4df11b83444d502b760d91d24a492d12f5f26  cycle.nl
c056ff7b386a278cc67cf3223d6765231008aee0f6f33c84d616acbf40576d5c  duplicate-arm.nl
6ae13a667379edc934a2a3e1577f1c2fd3938c6845e73567559c64fded17d073  duplicate-name.nl
956cc6a19da130d5951a8a9c4a649a07b999aaf3abc26ac3add8fc610e67eae4  duplicate-variant.nl
3b5e652136a18251bed7fe9ba65cdf72b36744dadfac82e594e716081096f7ee  empty.nl
5215e36ce6734a1a93eb82241c2253b892658baab12e5dd58a04b0c05016058d  entry-control.nl
855ede3609ea4260397ca3b1d09dfe021befbf84a31743fcc25cb30158c09b92  extra-payload.nl
66890d57cb588b4a22403d13d5c4ca22dc3da56a8eba1d8d0ef97e42eca26e85  function-collision.nl
a396f429e499a7b81914fa541eed56488ff0a860de540beff3e0f1950c6cff0b  missing-arm.nl
2e7984909dfadeac411989a9cc8683727f3af14f5600f4931346ac428257bbaf  no-entry.nl
0fd656a003e671d34fc0da79d0e19d8ca103b4c58c0d649c4f409bc11bf01c37  one-empty.nl
8cb0e9e8ccc7008885671c7e33f1f4a496e219ee98681c7ffa7261b85f2566db  spec-reading-entry.nl
cbe46d625c1394403cabe9f494e669421280cdd8809339652114698c0755bba2  spec-reading.nl
7d7dc2eae533d7c78fbd365828902ff3485c79244e311d9cc1f66ee3f7493edb  transport.nl
849f475b04c2dfc44cd55bca20d0d9c24686a2b171895cf09456880aab8f0735  underscore.nl
0c143da12bdd177a31161ab7bd3f3df080d9a959f8de99f80eddf18aed9c2b9c  unknown-type.nl
61ddd24225b1ef17741d4824538100b50cb570ea9f8a62dd7a35b16897476dca  wrapped-cycle.nl
d766c471cce87f867b99dc9b5240cb819aa0ad128cbbd39900acbf4c17f475b9  wrong-actual.nl
3bd7e22bb96755c6a8e6d3645dec728da9cf00c1b9f5387dba8629c160ab8da9  wrong-arm.nl
7dd070a796d607efc8c1cee026bc143d939e7cb1358fd958d114258e38d0906f  wrong-constructor.nl
8c372d5405d7b7c2c9bd6694f1d59fa8c661f62e289830b2d85a425e84e90984  wrong-payload.nl
b262437467c42a854b61ef25929eade802dcf990932e9a61c992a87630a4306e  oracle.json
```

</details>

<details><summary>公開用の独自正例 transport.nl（2113 B）</summary>

```newlang
sum Reading {
    Empty,
    Fresh(usize),
    Cached(usize),
    Nested(Detail),
    Optional(Option<u8>),
}
sum Detail { Number(usize), }
sum Marker { Stop, Pass }
struct Header { sum: u8 }

fn sum(value: usize) -> usize {
    value
}

fn detail(input: Detail) -> usize {
    match input {
        Number(value) => { sum(value) },
    }
}

fn option(input: Option<u8>) -> usize {
    match input {
        None => { usize(39) },
        Some(value) => {
            assert(value == u8(17));
            usize(41)
        },
    }
}

fn forward(input: Reading) -> Reading {
    let saved = input;
    saved
}

fn select(first: bool, value: usize) -> Reading {
    if (first) {
        return Reading::Fresh(sum(value));
    } else {
        Reading::Cached(sum(value))
    }
}

fn observe(input: Reading) -> usize {
    match input {
        Empty => { usize(23) },
        Fresh(value) => { sum(value) },
        Cached(value) => { assert(value == usize(71)); usize(83) },
        Nested(inner) => { detail(inner) },
        Optional(inner) => { option(inner) },
    }
}

fn mark(input: Marker) -> usize {
    match input {
        Stop => { usize(101) },
        Pass => { usize(103) },
    }
}

fn main() -> unit {
    let first = select(usize(1) < usize(2), usize(71));
    let forwarded = forward(first);
    let second = forward(select(usize(2) < usize(1), usize(71)));
    let a = observe(forwarded);
    let b = observe(first);
    let c = observe(second);
    let d = observe(Reading::Empty);
    let e = observe(Reading::Nested(Detail::Number(usize(89))));
    let f = observe(Reading::Optional(Option<u8>::Some(u8(17))));
    let g = observe(Reading::Optional(Option<u8>::None));
    let h = mark(Marker::Pass);
    let i = mark(Marker::Stop);
    let header = Header { sum: u8(9) };
    let sum = header@sum;
    assert(a == usize(71));
    assert(b == usize(71));
    assert(c == usize(83));
    assert(d == usize(23));
    assert(e == usize(89));
    assert(f == usize(41));
    assert(g == usize(39));
    assert(h == usize(103));
    assert(i == usize(101));
    assert(sum == u8(9));
    unit
}
```

</details>

独自負例（cycle.nl、64 B。未使用でも登録時に拒否）

```newlang
sum Left { Empty, Next(Right) }
sum Right { Empty, Next(Left) }
```
