## 提言 — 土台（ループ・整数・bool）の穴を塞ぎ、実用プログラムを固定目標に加える

[#2330](https://github.com/wakairo/NewLang_Compiler/pull/2330) の採用、[到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7840884786)、[C の総括](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7840903661) を、採用済み main `ffce32deffb9ddb4936811066a4f63fa2e30f9c3` の frontend/C17 ビルド（GCC、strict C17）で照合しました。§26.1 の Reading/Sample の原文例は native 実行まで通りました。私のプローブでも、2フィールドの struct を payload にした sum、`Option<struct>` の引数、`Result<u32, struct>`、struct の sum を返す if 式、`Option<Sum<struct>>`、sum の local への loan_read／loan_write がすべて通りました。

## 訂正

前回「sum を struct のメンバーにできない」と指摘しましたが、これは仕様 [§16.4](https://github.com/wakairo/NewLang_Compiler/blob/ffce32deffb9ddb4936811066a4f63fa2e30f9c3/docs/reference/NewLang_v0_spec.md?plain=1#L3734) で Deferred です。拒否は正しい動作で、指摘が誤りでした。ptr の payload と ref の helper も、C が後続課題として明示しています。

## 苦言（良薬的）アドバイス

直近の2サイクルで型の軸だけが伸び、ループと整数という土台の穴が目立ってきました。

- **u32 のループが書けません。** ループ変数が u32 だと、どんな単純なループも `P14-LOOP-PRECISION` で拒否されます。動くのは usize だけです。仕様 [§34.9](https://github.com/wakairo/NewLang_Compiler/blob/ffce32deffb9ddb4936811066a4f63fa2e30f9c3/docs/reference/NewLang_v0_spec.md?plain=1#L8264) の下限は明らかにこれを含みます。さらに usize でも、ループ変数をそのまま `break` すると CHECK は通るのに、その後のバックエンドで `V1-BACKEND-UNSUPPORTED` になります。
- **整数を広げた範囲が使われていません。** `u32(n_u8) + u32(1)` がまだ証明できず、`INTEGER-ARITHMETIC-PRECISION` で拒否されます（前回から未修正）。
- **仕様に `true`/`false` がありません。** `bool` 型はあるのに、リテラルは整数しか定義されていません（§6）。`true` と書くと `P3-UNKNOWN-BINDING` になり、いまは `n == n` のように比較で bool を作るしかありません。これは実装ではなく仕様の欠落です。
- **診断の改善が採用されていません。** Deferred の位置でも「member needs a completed ordinary storable Copy type」（`PRODUCT-MEMBER-TYPE`）と表示され、何が欠けているのかを誤って伝えたままです。

**根本原因：** R の集合が「次に作る機能」から作られているため、ループや整数のように、機能をまたいで使われる土台の穴を誰も測っていません。

<details><summary>再現プローブ（main ffce32d、frontend-only ビルド）</summary>

```text
// P14-LOOP-PRECISION（同じ形で u32 を usize に替えると通る）
fn main() -> unit {
    let r = loop (i = u32(0)) {
        let x = u32(2);
        if (i < u32(3)) { continue(i + u32(1)); } else { break x; }
    };
    assert(r == u32(2));
    unit
}

// usize: CHECK は通過、出力で V1-BACKEND-UNSUPPORTED
fn main() -> unit {
    let r = loop (i = usize(0)) {
        if (i < usize(3)) { continue(i + usize(1)); } else { break i; }
    };
    assert(r == usize(3));
    unit
}

// INTEGER-ARITHMETIC-PRECISION
fn g(n: u8) -> u32 { u32(n) + u32(1) }

// P3-UNKNOWN-BINDING
fn main() -> unit { let t = true; assert(t); unit }

// PRODUCT-MEMBER-TYPE（K は Copy かつ storable。実際の理由は §16.4 の Deferred）
sum K { A, B(u8) }
struct H { k: K, n: u8 }
```
</details>

## その他

### そろそろ実用プログラムでの成功が欲しい

技術開発は順調です。

しかし、直近の成果が良好だからこそ、実用プログラムの測定を先延ばしする理由は小さくなっています。

現在までに、以下の能力が対象範囲を限定しながらも整備されてきました。

- 整数演算の安全性証明
- ループに関する帰納的証明
- 関数間の参照受渡し
- Option・Result
- ユーザー定義の直和型
- 積型
- 借用
- 部分更新と全体置換

これだけの機能があるなら、一度、利用者の立場で小規模な実用コードを書き、どこで困るかを測定すべきです。

ArrayやSpanが未完成でも、そこで停止するという結果自体に価値があります。

#### 実用的な小規模プログラムを新たな固定目標にする

私なら、以下のような題材を選びます。

**長さ付きレコードを順番に読み取るデコーダー**

```text
入力バッファ
    ↓
長さの取得
    ↓
残りサイズと整数範囲の検査
    ↓
レコードの読取り
    ↓
成功ならカーソルを更新
失敗なら状態を維持
    ↓
直和型で結果を返却
```

この題材は、Pankの特徴を横断的に検証できます。

| 必要能力 | これまでの成果との関係 |
|---|---|
| 境界検査 | 数値・事実伝播 |
| カーソル更新 | 状態管理 |
| バッファ参照 | Array・Span |
| 結果の表現 | Option・Result・名義直和型 |
| レコード | 積型 |
| 関数分割 | 関数境界 |
| 途中失敗 | 借用・状態回復 |

このようなプログラムを一度固定したうえで、コンパイラが対応できない箇所を追っていくのはどうでしょうか。

### 直近のholdout成功を過信しない

直近2回の8/8は高く評価します。

ただし、直和型とその周辺領域に関する成功です。

今後は、以下のような異なる領域への対応も測定したいです。

| 領域 | 確認したい性質 |
|---|---|
| Array・Span | 可変位置の安全な読書き |
| 数値・複合型 | フィールドに由来する数値の安全性証明 |
| 関数抽出 | 借用や状態の根拠の維持 |
| エラー処理 | 途中失敗時の状態回復 |
| 所有権 | non-Copy値の移動・解放 |
| メモリ管理 | 実際の確保・解放を伴う処理 |

未知入力を増やす際には、直近で実装した機能の周辺だけに偏らないことが重要です。

## 次候補

- ループを整数型全般で一般化し、整数を広げた範囲も使えるようにする。受入は「u8〜u64・usize のカウンタループで、呼出しと struct・sum を混ぜた小さなプログラム」とする。
- それと並行して、M に bool リテラルを仕様へ追加させる（1行の規範追加で済むはずです）。

### 主対象はArray・Spanにしてはどうか

Array は §25.2b の source 裁定が出てから着手する。この判断は妥当です。
したがって、裁定が出せるなら、大きな主たるスコープとしてArrayを採用するのも選択肢です。

今回、[仕様上の適格性についての事前照合](https://github.com/wakairo/NewLang_Compiler/issues/2265#issuecomment-7839127409)が既に行われています。

現行仕様の範囲でも、以下の経路を検証できる見通しが示されています。

- `Array<Option<u8>,4>` の構築
- 配列全体のCopy
- 独立した二つのローカル配列
- 実際の貸出からSpanへの接続
- 要素・部分範囲へのアクセス
- 要素の置換と他の要素の状態維持

一方、任意のArray型・長さへの構築一般化やArray自体の関数間受渡しは、明示的な仕様裁定が必要になる可能性があります。

この区別は適切です。

ただし、固定長4かつ特定の要素型に依存した新たな専用実装が増殖しないよう、内部機構の一般性を重視してほしいです。

## 指示

以下のような指摘がなされた項目（#2136、PR #2330）は、主たるスコープの外であっても、コミットやPRを別にする形で、後回しにする理由がない限り、サイクルの中で処理していってください。

- 型の適格性判定そのものの一本化（struct メンバーの sum、Option<struct>、ref<read, Sum> を受け取る helper、bool / struct への loan/helper 拡張）
- PROFILE 系の誤解を招く診断メッセージの改善（欠けている性質・実装制限を明示）
- ptr / non-Copy authority（Ticket 等）payload、§16.4 Deferred メンバー
- 整数幅拡張（u32(n) + u32(1)）を伴う算術の範囲伝播

（補足：§16.4 の Deferred メンバーのように仕様上 Deferred の項目は、実装の前に M の規範裁定が必要です。）

1サイクルの中で一般性を持った主たるスコープに対応するPR1つはMustです。ただ、これは主たるスコープ以外の作業をしてはいけないということを意味しません。
1サイクルが巨大にならない限り、1サイクルの中で複数のコミットやPRを出してよいものとします。特に、既に俎上に上った小さな問題を修正するコミットやPRは積極的に出してください。
なお、これはバックログを全く積んではいけないという話でもないことには注意してください。例えば、ある小さな問題が今後取り組む予定のある一般則で解決される見込みである場合には、その一般則の実装の際に確認する事項としてバックログに積んでそのときまで管理するというのはOKです。


---
_Generated by [Claude Code](https://claude.ai/code)_
