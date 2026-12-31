# Pank Minus 0.7 の固定抜粋

元の仕様本文は [677dd17f](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md)です。各引用の範囲を示します。

---

仕様本文 1199–1246行

## 5.2 ordinary scalar / quantity arithmetic

`iN` / `uN` の通常算術、および`usize`のquantity arithmeticは、
結果がその型の表現可能範囲に入ることを precondition とする。

precondition をコンパイラが証明できなければ compile error。
真の値の前提は §8.4 の `assert` により利用者が引き受けられる。数値専用の `unchecked` は Deferred。

同じ `iN` 型どうし、又は同じ `uN` 型どうしの二項算術は次のとおり。下の `T` は operand の同じ厳密型を表す。

```text
T + T -> T
T - T -> T
T * T -> T
T / T -> T
T % T -> T
```

商と余りは §5.4 の前提・結果に従う。`iN`／`uN`／`usize` の単項 `-` の公開演算は Deferred。型付き負数 literal は §6、`mN` の単項 `-` は §5.3 に従う。

`usize` は v0 で少なくとも:

```text
usize + usize -> usize
usize - usize -> usize
usize * usize -> usize
usize / usize -> usize
usize % usize -> usize

usize == usize -> bool
usize != usize -> bool
usize <  usize -> bool
usize <= usize -> bool
usize >  usize -> bool
usize >= usize -> bool
```

を持つ。

`+` / `-` / `*` は数学的結果が`usize`で表現可能であることを要求する。
`/` / `%` は除数が0でないことを要求する。

shift / bitwise operationは`usize`のv0 core requirementとしない。

同じ `iN` 型どうし、及び同じ `uN` 型どうしにも、`==`、`!=`、`<`、`<=`、`>`、`>=` を定義する。いずれも実値を比較し `bool` を返す。大小関係はその型の符号付き又は符号なしの数学値に従う。型又は幅の異なる operand に比較のための暗黙変換は行わない。比較から得た事実の保持と失効は §34.7 に従う。

一つの式に二項演算を並べる時は、`*` `/` `%`、`+` `-`、比較、`&&`、`||` の順に先に結びつく。同じ順の算術は左から結びつく。shift は比較より先に結びつき、ほかの算術や shift と並べる時は `{ }` で分ける。比較は連ねられない。別の順にまとめる時は、項に字句 block `{ … }` を置く。結びつき方によらず、項は §7.1 の記述順で評価し、前提は途中の計算ごとに求める。


---

仕様本文 1308–1322行

## 5.6 conversion と reinterpretation

### value conversion

```text
T(x)
```

は、§21.8 に列挙する core 整数型又は `byte` の綴り `T` と、通常の値式 `x` を一つ持つ明示的な値変換である。対象型はその core 型に確定し、同じ綴りの普通の callable を探さない。引数が §6.1 の十進 payload なら整数 literal の規則を適用する。

値変換はこの節で定義する型の組について数学的な値を保ち、`x` が `T` で表現可能であることを precondition とする。型の組・引数形・値域が不適格ならその理由で拒否する。

`usize` と他の数値型の間でも、変換先で表現できる場合に限り値を変換できる。
整数の値変換から ptr provenance、`Storage`、BackingRegion identity は得られない。


---

仕様本文 1356–1386行

# 6. literal

## 6.1 整数 literal

v0 では bare integer literal を expression としない。

例:

```text
i32(-2)
u8(255)
usize(3)
m32(10)
```

整数 literal は、§21.8 に列挙する core 整数型の正確な綴りと、括弧内の十進 payload の組である。payload は十進数字列又は負号に続く十進数字列とし、数学的整数として対象型の値域と照合する。Array の長さの十進記法は型引数に属する（§25.2b）。

同じ core 整数型の綴りに通常の値式を渡す形は §5.6 の明示変換となる。例えば `u8(1)` は literal、`u8(x)` は値変換である。引数の個数・型・値域で失敗した経路から別の経路へ切り替えない。普通の callable の呼出しは §21.8 の字句 lookup に従う。名義型は、layout が一致しても整数 literal の対象型にならない。

wrap / saturate / modulo は行わない。

`i32(-2)` の負号は literal の payload に属する。同じ形式で signed minimum を表現できる。

## 6.2 `bool` literal

値式の大小文字を区別した正確な綴り `true` と `false` は、それぞれ厳密な core `bool` の真と偽を表す literal である。副作用や依存を持たず、通常の Copy および Discardable の規則を適用する。宣言・束縛と label の位置は §21.8 に従う。

`if` の型検査と分岐は §27.4、`assert` は §8.4 に従う。数値との暗黙変換及び `bool(y)` による数値変換は v0 の公開 source に含めない。

---


---

仕様本文 1433–1462行

## 7.4 lazy control operation

`&&`、`||`、`if` は lazy / conditional operation とする。`if` の公開形式は §27.4 に従う。`&&`／`||` の公開形式は次のとおり。

```text
bool_operand := selected_single_comparison | bool_term
bool_term    := '!' bool_term
              | '{' logical_expression '}'
              | bool_literal
              | lexical_value
              | selected_copy_field_read
              | ordinary_direct_call
logical_expression := and_expression ('||' and_expression)*
and_expression     := bool_operand ('&&' bool_operand)*
```

各項は厳密な core `bool` 値を一つ生じる。比較は既存規則で適格な一つの比較、literal は §6.2、lexical value は利用可能な普通の束縛の読出し、field read は §17.1 の選択済みの固定 Copy field の読出し、direct call は §18 の選択済みの通常直接呼出しとする。比較の両辺・call の実引数を含む各子式には、それぞれの型・source・効果・scope の規則を適用する。

論理式は `if` の条件、`let` の初期化、関数の結果式や `return` の値など、その式の使用を既存規則が認める位置で core `bool` 値を一つ返す。通常の `if (ready && probe()) { … } else { … }` で `probe()` がその位置で適格な bool 戻り値の直接呼出しなら、`ready` が偽のとき呼出しは0回、真のとき1回。call の効果は実際に評価された辺にだけ生じる。`assert` の述語には §8.4 の追加制約を適用する。

結びつく順は §5.2 に従う。`!` は二項演算より先、呼出しと field の参照より後に結びつき、`bool` を反転する。`if` の条件、`assert(...)`、型付き literal の括弧は各構文の区切りであり、式をまとめる丸かっこは無い。

到達する項を左から右へ一度ずつ完全に評価する。比較の左右も記述順に評価する。`&&` は最初の偽で偽、`||` は最初の真で真を返し、後続の項を評価しない。全項に到達した場合は最後の項の値が結果になる。

短絡で評価しない項にも、構文、名前解決、静的型、その文脈の適格性の検査を適用する。演算の評価時前提は、実際にその演算へ到達する全ての実行辺で成立する必要がある。`&&` の後続項には先行する全項が真の辺から、`||` の後続項には先行する全項が偽の辺から入る。その辺で同じ実値又は有効な memory version に結びつく失効していない事実を使える。すべての実行で評価されない項にも静的検査を適用する。既存規則で型と構文が適格な演算であれば、定数ゼロを除数とする場合でも、非ゼロの前提はその演算へ到達する実行辺で要求する。`false && (u8(1) / u8(0))` は静的に不適格である。丸かっこではまとめられず、商の型も `bool` ではない。

`++` / `--` は v0 に入れない。

---


---

仕様本文 1507–1539行

## 8.4 assert

`assert(P)` は一つの `bool` 式を取る core operation で、結果は `unit`。名前は通常どおり先に字句束縛を解決する。core operation が選ばれた場合に、

> programmer がこの地点で P が真であると宣言する

operation である。

P が false なら contract violation / NewLang UB である。

実行モード:

- `contracts=check`: §7.4 に従って P を一度評価する。偽なら診断 trap、真なら `unit` を返して続行する。
- `contracts=assume`: runtime check を省略でき、compiler は P を仮定する。適格な P が真である責務と、P の評価で到達する演算の前提は適用する。

公開 source の `P` は、次の物だけで組み立てる。短絡で評価しない項も同じ。

- 型付き literal、`bool` literal、直接 lexical local の Copy 値、§17.1 が選ぶ直接 local の固定 Copy field の値
- 直接 lexical local の span `s` の長さ `len(s)`
- 上の値とその計算結果への、`iN`、`uN`、`usize` の `+` `-` `*` `/` `%`
- 選択済みの比較と、§7.4 の `!`、`&&`、`||`
- 項をまとめるだけの `{ E }`

一覧に無い物は Deferred。`P` の中の計算の前提は、どちらの実行モードでも、その計算に到達する辺で静的に示す。`P` 自身が真であることは、その根拠に使えない。

### fact propagation

正常な続行で使えるのは、P が真であることから従い、実値又は有効な memory version に結びつく事実とする。`A || B` が真であることだけから、個々の項が真であるとは仮定できない。

依存する mutation / call / alias effect が発生した場合、fact は conservative に invalidate される。assertion は author の前提として位置・実値又は memory version に結びつける。§§34.1、34.7 の値の前提には、その操作で使う実値と一致して失効していない fact を使える。source issuer、権限、解放責務の履行、scope の延長、raw byte の Defined、EndRoot の条件を満たした証拠にはならない。§20.4 の ordinary API では到達し得る全合法呼出しでその前提が真になる責務がある。

---


---

仕様本文 6109–6206行

## 25.3 span type

v0は:

```text
span<read,T>
span<write,T>
```

をscope-bound contiguous access capabilityとして持つ。

ordinary spanのpropertyは:

- Copy
- Discardable
- nonescaping
- hidden scope identityを持つ
- hidden scope / semantic dependencyを持ち得る

である。

`Copy(span<...,T>)` / `Discardable(span<...,T>)` は `T` のpropertyに依存しない。
spanはcovered valuesをownしないためである。

`span<write,T>` はmutation authorityでありexclusive authorityではない。
複数のwrite spansがoverlapしていてもよい。

spanはlifetime-ending authorityを持たず、covered elementを`take` / `destroy`する権限を生成しない。
`exclusive span`はv0 coreに導入しない。

従ってwrite spanだけからLLVM `noalias` 等を導いてはならない。

## 25.4 span abstract semantics

`S: span<mode,T>` と `len(S) == n` がliveなら、
Sは **0個以上のcurrent live `T` object locations** の
contiguous sequenceへのcurrent access capabilityを表す。

`n > 0` の場合、そのsequenceは一つのlive BackingRegion内にあり、
covered elementsをconceptually:

```text
E[0], E[1], ... E[n-1]
```

とし、少なくとも:

- 各 `E[i]` はcurrent live `T` object/subobject
- index orderとmemory orderが一致する
- adjacent element start間のstrideは `sizeof(T)`
- 覆われるすべての要素の byte 範囲は同じ live BackingRegion に属する。
- modeに応じたread/write accessがbody scope中成立する
- covered element locations / required root lifetimesがspan scope中失効しない

ことを要求する。

`n == 0` の場合、live `T` objectもbacking byte rangeも一つもcoverしない。
そのためabstract semantics上:

- first-element ptr
- one-past ptr
- null ptr
- dummy T object
- BackingRegion identity
- zero-byte / dummy backing allocation

を要求しない。

zero-length spanがnon-empty parentからderiveされた場合、implementationがparent BackingRegion informationを
内部表現として保持してもよいが、それはzero-length span validityのsemantic requirementではない。

implementationはspanをmachine address + length等へloweringしてよいが、
そのrepresentationはsource semanticsではない。

## 25.5 span does not freeze values

spanのlivenessは、covered elementsの **current semantic valueが不変であること** を意味しない。

aliasing `ref<write,T>` / `span<write,T>` 等から、
covered elementを`replace` / `store`してよい。

span自身が要求するのは主に:

- covered T object/subobject incarnationの継続
- location / backing stability
- access authorityの継続

である。

span自身はcovered elementのcurrent-value identityへblocking semantic dependencyを自動追加しない。

例えば `span<read,Option<T>>` からelement refを取り、
さらに`Some` payload refを取得した場合、
payload refだけがそのspecific conditional occurrenceへのdependencyを追加する。

従ってwhole-array/element replaceでfixed element incarnationが維持されるならspan自体は残り得るが、
old payload occurrenceへ依存するcapabilityは通常の`Reset` conflict ruleに従う。


---

仕様本文 6207–6237行

## 25.6 len / element

```text
len(s: span<mode,T>) -> usize
```

はsafe total operationである。

index projection:

```text
element(
    s: span<mode,T>,
    i: usize
) -> ref<mode,T>
```

はprecondition:

```text
i < len(s)
```

を持つ。

result refはspanのscope dependencyとsemantic dependencyを継承し、
spanより長生きしてはならない。

`element` はrange capabilityからpoint capabilityへのtyped projectionであり、
pointer arithmeticをsource semanticsとして導入しない。


---

仕様本文 6317–6333行

## 25.8 read/write authority reduction

```text
span<write,T> -> span<read,T>
```

はsafe total authority reductionとする。

reverse conversionは提供しない。

この関係はordinary `ref<write,T> -> ref<read,T>` と同じである。

§11.4と同様に、already-selected contextが`span<read,T>`を要求する場合、
`span<write,T>`をbuilt-in contextual weakeningで使用してよい。
型を書いた構成子 `Option<span<read,T>>::Some(…)` の中身も、この選択済みのcontextに当たる。`Option<span<write,T>>` の値を `Option<span<read,T>>` として使うことはできない。
candidate lookup / overload rankingのgeneral implicit conversionにはしない。


---

仕様本文 6369–6439行

## 25.11 scope / function boundary

span は ordinary ref と同様に scope-bound / nonescaping である。次は capability の意味条件であり、v0 で選ぶ source 位置は §25.9 と本節の「普通の関数の仮引数」に従う。

意味条件:

- function parameterとして受け取れる
- nested function/callableへより短いscopeで渡せる
- local aggregateに包む場合もdependencyを保持する
- persistent fieldへ保存できない
- globalへ保存できない
- escaping closureへcaptureできない
- dependency sourceより長いscopeへ持ち出せない
- ordinary function resultとしてreturnできない

とする。

従ってv0では:

```text
fn tail(s: span<read,T>) -> span<read,T>
```

のようなborrowed-result APIを一般には書けない。

必要なら:

- `(start, count)` 等のordinary valueを返し、caller側で`subspan`する
- caller-owned lexical block内でsubspanを作る
- nonescaping callback / loan bodyでderived spanを使用する

等を用いる。

`ResultScopeDeps = InputScopeDeps(...)` のようなinterprocedural borrowed-result lifetime polymorphismは、
spanだけのためには導入せずDeferredとする。

これはspan固有の問題ではなく、ordinary refをfunctionから返せないv0の既存境界と同じである。

### 普通の関数の仮引数

普通の非 generic 関数の仮引数の型に、`span<read,T>`、`span<write,T>`、`Option<span<read,T>>`、`Option<span<write,T>>` を使える。この位置の `T` は、§25.2b の要素型のうち、数値型、`bool`、`byte` と、それらだけから成る積及び固定 Array とする。

- **渡せる値。** 実引数は、生きた貸出又は仮引数から §§25.7–25.9 に従って得た実 span、又は §31.1 の入口が作る span とする。要素型は厳密に一致させる。`write` の実引数は `read` の仮引数に §25.8 の弱化で渡せる。逆は拒否する。長さ0の span も渡せる。固定 Array からの暗黙の変換はない。
- **`Option`。** `Option<span<mode,T>>` の値は、実引数の位置で `None` 又は `Some(実 span)` から構築するか、同じ型の仮引数をそのまま渡して与える。§31.1 の入口も、この値を作れる。仮引数は §26 の exhaustive な by-value `match` で使う。`None` と、長さ0の span を持つ `Some` は別の値である。target のアドレス表現が空であることだけで両者を同一視してはならない。
- **寿命。** 実引数の span は、元の貸出の scope と §13.5a の依存をすべて保って渡る。`subspan`、`Option` の構築と `match`、次の関数への受渡しでも失わない。span と `Option` の値を、結果、field、その他の保存位置、呼出しより長い scope へ出せない。span の仮引数を得ても、元の Array や root の寿命を終える権限は生じない。
- **束縛。** span と `Option<span<mode,T>>` の束縛は、`loan_read`／`loan_write` の対象にしない。仮引数が表す範囲と長さは、その束縛の scope の間変わらない。`if`、`match`、`loop` の結果や `loop` parameter として、span を選び又は運ぶ形はここで選ばない。
- **本体の検査。** 実引数の長さを仮定しない。`len(s)` は、呼出しの間変わらない未知の `usize` とする。§25.6–7 の範囲の条件は、本体が確かめた事実から証明する。caller だけが確かめた条件は使えない。
- **重なり。** 仮引数どうし、及び仮引数の span と他の ref が同じ要素を指さないことを仮定しない。型の上で重なりうる要素への書込みの後は、どの仮引数から見た現在値の事実も残さない。先に読んで束縛した値、範囲、長さは変わらない。actual の対応を当てはめる検査をこれに代えるときは、関数の中からの呼出しと `Option` を通した呼出しを含むすべての呼出しで行い、呼出しで確かめるまで重なりが無いものとして受理しない。`span<write,T>` は排他ではなく、`noalias` を導かない。
- **呼出しの後。** `span<write,T>` を渡した呼出しは、範囲全体への Change とする（§25.12）。caller は、重なりうる要素の現在値の事実を、どの束縛から見たものも残さない。関数が他の仮引数を通して起こす Change、Reset、EndRoot、Unknown も、範囲の依存を持つ値に対して §§13.5b、17.4、26.17–18 の競合条件で照合する。
- **直和の payload。** 直和の payload 又はその内側にある固定 Array から得た span は渡せない。関数が受け取った ref から span を作る場合は、呼出しごとに実際の元で判定する。

代表例:

```newlang
fn find(s: span<read,u8>, x: u8) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { return true; } else { continue(i + usize(1)); }
        } else { return false; }
    }
}

fn find_or(s: Option<span<read,u8>>, x: u8, missing: bool) -> bool {
    match s {
        None => { missing },
        Some(present) => { find(present, x) },
    }
}
```

`find_or(Option<span<read,u8>>::None, u8(1), true)` は `true` を返す。長さ0の span を `Some` で渡した場合は `false` を返す。

---

仕様本文 7652–7695行

## 27.5 loop expression

loop は loop-carried state を parameter values として明示する value-producing control construct である。

公開形式を次に示す。

```text
loop_expression :=
    'loop' '(' [loop_parameter_list] ')' lexical_block

loop_parameter_list :=
    loop_parameter (',' loop_parameter)*

loop_parameter :=
    parameter_name '=' expression
```

ここで:

- `loop` は§21.8のcurrent structural reserved setに属し、ordinary function / parameter / local等のordinary lexical nameとして導入できない。
- lexer-wide dedicated keyword token kindは要求しない。
- parameter-list parenthesesはmandatoryであり、general grouping expressionを導入するものではない。
- zero parameter loopはexactly `loop () lexical_block`。
- parenthesisを省略した `loop lexical_block` / `loop { ... }` shorthandは本closed profileに含めない。
- loop parameter listのtrailing commaは許可しない。
- `parameter_name` はfresh ordinary lexical binding nameであり、同一loop parameter list内で互いにdistinctでなければならない。
- `parameter_name` に §21.8 の distinguished core 綴りと構造語を使用できない。
- admissibleなouter ordinary bindingと同じspellingを使う場合は、loop body内でそのouter nameを通常のinner lexical bindingとしてshadowする。

### parameter static type / initializer

loop parameterへsource-visible type annotationは本closed profileで追加しない。

各initializer expressionのnormal completionはexactly one valueを生成しなければならない。
そのvalueのstatic typeを対応するloop parameterのstatic typeとする。

initializer expressionsはleft-to-rightに評価する。
評価時のname lookupは**loop parameter導入前のouter pre-loop lexical environment**だけを使う。

従って:

```text
loop (a = outer_a, b = a) { ... }
```

---

仕様本文 8502–8553行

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
| `nonnull r: ref<read,T>`（`T` は §31.2 の C の型） | `const T *` | 停止 |
| `nonnull r: ref<write,T>`（同じ） | `T *` | 停止 |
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


---

仕様本文 8574–8587行

### C の側の約束

次は境目で確かめられない。呼ぶ側の C がすべて守る。

1. 範囲の全体が、要素の型で読める、生きた、初期化済みの領域である。`ref<write,…>` の指す先と `write` の範囲も、本体が先に書く場合を含めて初期化済みで、書込みもできる。`bool` の要素は0か1である。`Option<V>` の `NULL` でない引数でも同じとする。
2. `cstr` の引数は、終わりの0まで読める。
3. 呼出しの間、ほかのスレッドや signal handler が、その領域を解放せず、書き換えない。`write` の領域は、読みもしない。この関数から呼ばれる C の関数も、その領域を引数として渡された時を除いて、同じとする。
4. 同じ記憶を、別の番地の二つの引数として渡さない。
5. 生成されたヘッダの宣言を通し、その仮引数の型のポインタで呼ぶ。型の違うポインタの警告を、キャストで消さない。ただし、`char`、`signed char`、`unsigned char` の並びを、`uint8_t` 又は `int8_t` の範囲へキャストして渡すのはよい。
6. 呼出しが戻る前に、`longjmp` や、スレッドの取消しなどで、その実行を打ち切らない。signal handler から打ち切ることも同じとする。プログラム全体の終了は、ここに含めない。
7. C の型の引数は、呼出しの間ずっと生きた object を指す。`write` の C の型の引数を通して、C の関数が解放し又は書き換えうる領域は、ほかのどの引数の範囲とも、ほかの C の型の引数が指す object とも重ならない。`write` の範囲は、C の型の引数を通して C の関数が読みうる領域と重ならない。

約束に反する呼出しは未定義動作とし、Pank の保証に含めない。約束を守った呼出しについては、普通の Pank の関数と同じ保証が成り立つ。§20.4 の普通の関数の責任は、この入口でも変わらない。`export(c)` の関数は、上の約束のほかに、呼ぶ側だけが知る条件を前提にできない。


---

仕様本文 8617–8643行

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

