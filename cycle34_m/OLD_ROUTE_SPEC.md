# 古い専用の道を外す時の、仕様の文案（#2596、第35回用、Track M）

main `c62b9eaf` の本文、タグ `spec-minus-0.7`、旧 Draft 17.49 と照らした。採用はCまたはオーナー。

## 0. 裁定（C、第34回の締め #2136 issuecomment-8287289714）と、残る文

**案Aに決まった（足さずに断る）。`main` の結果は `unit` だけ。** main `f0115b33` の仕様の本文は、2つとも裁定と合っている。本文の直しは無い。下の2つを、古い道を外す実装のPRに入れる。**実装と同じPRに入れること。** 先に入れると、知らせが実際の動きと合わない。

**errata 文書**（`docs/reference/NewLang_Minus_0_7_Errata.md`）。「実装の不具合の知らせ」の表に2行を足す。`PR` はその時のmainのcommitに替える。

> | `PR` より前の main。`compiler-minus-0.7` と `0.7.1` を含む | `Array<Option<u8>,4>` を借りた中で、`array_element(r, usize(1))` の形を受理した。§25.2 は、この書き方を公開していない | `PR` 以後は断る | `element(array_span(r), usize(1))` と書く。自分で宣言した `array_element` という関数は、今までどおり使える |
> | 同じ | `unit` でない結果を返す `main` を持つ unit から、本体の形によっては、結果を捨てる実行プログラムを作った。§28.1 の入口は `fn main() -> unit` だけである | `PR` 以後は、実行するプログラムのCを作る時に断る。`--check` と、`export(c)` の成果物は変わらない | `main` の結果を `unit` にする。値を確かめるなら `assert` を使う |

どちらも受理してはいけない物を受理していただけで、受理したプログラムのメモリの安全が壊れる話ではない。表の前の「適合の分母も変わらない」は、そのまま当てはまる。

**診断**

| 形 | 今 | 直した後 |
| --- | --- | --- |
| 宣言の無い `array_element(r, i)` | `P3-UNKNOWN-CALLEE`「unknown semantic callee」 | 番号は同じ。案内に `element(array_span(r), i)` を出す |
| 実行するプログラムで、`main` の結果が `unit` でない | `V1-BACKEND-UNSUPPORTED`、`error(unsupported)` | 番号は変えなくてよい。ただし、仕様の規則なので「まだ対応していない」と読める言い方を避ける。例：「a program starts at fn main() -> unit; this main returns usize」 |
| `ARRAY4-INDEX-…`、`ARRAY4-PARENT-…`、`ARRAY4-MATCH-PROFILE` など、閉じた形だけの番号 | 閉じた形の検査が出す | 検査と一緒に無くなる。仕様は診断の番号を定めていないので、仕様の直しは無い |

台帳（DI）の新しい行は要らない。仕様の決定は変わっていない。

## 1. `array_element` の閉じた形

**今の仕様に、この形は無い。** 「§17.32.5〜7」は旧 Draft 17.42〜44 の節で、今の本文には引き継がれていない。本文の §25.2 は、反対のことを書いている（`spec-minus-0.7` の5869行も同じ文）。

> 実 source の要素アクセスは §25.9 の span 経由とする。standalone の `array_element`、`array_element_ptr`、添字構文、ptr の decay はこの概念 operation から公開されない。

だから「普通の読み方と同じ物として扱う」と決めるなら、直しではなく、**版に無い書き方を1つ足す**ことになる。

### 案A（採用）：本文は変えず、コンパイラが断る

- 本文の直し：無し。
- 診断：`array_element` という名前の宣言が見つからない時だけ、今の `P3-UNKNOWN-CALLEE` のまま、`element(array_span(r), i)` を書き換えの例に出す。利用者が自分で宣言した `array_element` は普通の関数で、今も通る。これは変えない。
- errata文書に記録する（文は0節が正しい）。


- 失う物：仕様の外の受理だけ。同じ意味の書き方がすでにあり、番号も長さも自由で、一般の道でCになる。リポジトリでは3本が書き換えの対象になる（`tests/p2045/two.nl`、`tests/p2050/present.nl`、`tests/p2058/update.nl`）。3本とも、書き換えた版はCになり、ASanとUBSanつきで実行して正常に終わった。`tests/p2338/` の `array-call-lexical.nl` と `array-call-retained-body.nl` は、自分で宣言した関数を呼ぶ例なので、そのまま残す。乱数などの44本は、作る道具の側を直す。
- 理由：書き方が2つあっても、できることは増えない。版に無い物を、コンパイラが受けていたから仕様に足す、という順は逆になる。

### 案B：書き方として足す（採らなかった）

§25.2 の上の文を、次に替える。

> 実 source の要素アクセスは §25.9 の span 経由とする。`array_element(r, i)` は `element(array_span(r), i)` と同じ意味の書き方で、前提、結果、依存も同じとする。`array_element_ptr`、添字構文、ptr の decay は公開されない。

- 名前を1つ増やすので、利用者が同じ名前の関数を宣言した時は宣言の方を選ぶ、と決める必要がある（今の2本の試験がこの形）。
- errataの追加（A20）と台帳が要る。「追加」なので、版の適合には数えない。
- 閉じた形だけを仕様に書く案は勧めない。番号が数字だけ、長さ4だけという線に、意味の上の理由が無い。

### 旧案との対応

| 旧 Draft 17.49 | 内容 | 勧める裁定 |
| --- | --- | --- |
| §17.32.5 | `Array<Option<u8>,4>` の要素1つを、借りた中で読む | 案A：INTENTIONALLY REPLACE（§25.9 の span が含む。今の本文ですでに済んでいる） |
| §17.32.6 | `Some` を0か1個含む初期値 | KEEP（§25.2b の普通の構築で書ける。`present.nl` を書き換えて確かめた） |
| §17.32.7 | `match` の腕から、別の局所へ書く | KEEP（普通の `match` と貸出しで書ける。`update.nl` を書き換えて確かめた） |
| DI-006、DI-007 | 字句の貸出し、投影の由来と依存 | KEEP |

## 2. `main` の結果が `unit` でない時

**今の文のままで、断るのが正しい。** §28.1 の「普通の実行 entry」は、「実行する unit の入口は … `fn main() -> unit` とする」「その他の型・引数形を入口にしない」と書いている。文の直しは要らない。

**ただし「全部断る」のは、実行するプログラムのCを作る時だけ。** 次の2つは、今の文では正しい。

| 使い方 | 今の文 | main `5b1a13b0` |
| --- | --- | --- |
| `--check` だけ | 正しい。「入口のない unit も型・定義を検査できる」「定義の検査と実行可能成果物の発行は別の判定」 | 受理 |
| Cに組み込む成果物（`export(c)` がある時） | 正しい。§31.1「`main` があれば普通の関数として検査するが、プログラムの入口にはせず」 | 受理 |
| 実行するプログラムのC | 断る | 形によって受理する（下） |

この裁定で断るようになるリポジトリの8本：`tests/p1492/` の `B-batch-advance.nl`、`M-max-bound.nl`、`Q-next-occupancy.nl`、`tests/p1499/` の `A-offset-composition.nl`、`B-repeat-advance.nl`、`tests/p1544/source/C-guarded.nl`、`tests/p1699/source/scalar-addition.nl`、`tests/p1703/source/scalar-control.nl`。

旧案との対応：旧 Draft 17.49 の例とsource profileも、実行の入口は `fn main() -> unit` だけを使っていて、`unit` 以外の結果を入口にする規則は見つからなかった（語で検索した範囲）。KEEP。

## 確かめ方

書き換えの3本と、`main` の8本は、リポジトリの `.nl` を main `5b1a13b0` に1本ずつ流して数えた。乱数などの本数はPの報告（issuecomment-8282379578）で、自分では数えていない。
