# 第15回 独立測定（Track R）の結果

原本は、この commit の親 `7574c3b9aef021d06830217a1cb32e02d7f9afc6` のまま変えていない。このdirectoryだけを後から足した。

- 候補 `26e6c8cb9917fd65ee07adc47cc69a6734a15cf9`、main `3ec29202994b3732206a35dd55a0ecbad39bdb26`
- 原本の一覧 `../SHA256SUMS` のSHA-256は `2d824e051f865b26fa883ae8335920ba516eb50226c1fdf9e1d32e6c6057eb65`
- このdirectoryのfileの一覧は `SHA256SUMS`

| 物 | 場所 |
| --- | --- |
| 正しい例82本 | `../groups/`、`../combo/`、`../normal/` |
| 悪い例30本 | `../bad/` |
| 悪い例の `main` を空にした版 | `empty_main/` |
| 実値と解放の回数の期待 | `../expect_good.py` |
| 悪い行、操作、理由、仕様の節の一覧 | `../expect_bad.json` |
| 仕様の読み方の記録 | `../NOTES.md` |
| 測定の道具 | `../tools/measure.py`（判定）、`timing.py`（時間） |
| 1本ごとの判定と診断 | `verdicts_good.tsv`、`verdicts_bad.tsv` |
| 測ったままの出力 | `raw_main.json`、`raw_candidate.json` |
| 1本ごとの時間 | `timing.tsv` |
| issueに書いた報告 | `report.md`、`report_sources.md` |

`verdicts_bad.tsv` の `same_line` は、行が合ったことだけを示す。診断の種類まで人が読んだ分類は `report.md` にある（B26だけは、種類が `unsupported`）。

## 時間の表について

`report.md` の時間は集計だけを残し、1本ごとの値を保存していなかった。`timing.tsv` は、保存のために同じ方法（1本ずつ、2つの版を交互に9回）でもう一度測った値で、報告の値とは別の測定である。集計は次のとおり。判定はすべて同じだった。

| 版 | 判定 | 本数 | 中央値 ms | 最長のfileの中央値 ms |
| --- | --- | --- | --- | --- |
| main | accept | 54 | 8.33 | 32.95 |
| main | reject | 88 | 1.90 | 43.97 |
| candidate | accept | 64 | 8.16 | 45.92 |
| candidate | reject | 78 | 1.74 | 24.77 |

`raw_*.json` の `ms` は、4本を並列に動かしながら測った値で、ほかの処理の影響を受けている。

## 固定の前に直した4件

4件とも、mainが断ったから気づき、仕様を読み直して書き間違いと確かめた。

### R03（3本）　§§5.2、34.8

直す前：

```
fn work(s: span<read,u8>, limit: i32) -> usize {
    work(s, i32(x))
```

直した後：

```
fn work(s: span<read,u8>, cap: u8) -> usize {
    let limit = i32(cap);
    work(s, x)
```

### C09　§25.9

直す前：

```
let last = array_span(element(rows, usize(2)));
store(element(last, usize(3)), u8(50))
let mid = total(array_span(element(rows, usize(1))));
let end = total(array_span(element(rows, usize(2))));
```

直した後（`set_last` と `row_total` は、`ref<…,Array<u8,4>>` の仮引数から `array_span` を得る関数）：

```
set_last(element(rows, usize(2)), u8(50))
let mid = row_total(element(rows, usize(1)));
let end = row_total(element(rows, usize(2)));
```

### C12　§7.4

直す前：

```
if (b == usize(0)) { false } else { a / b >= usize(2) }
```

直した後：

```
if (b == usize(0)) { false } else {
    let q = a / b;
    q >= usize(2)
}
```

### N07　§7.4

直す前：

```
if (tail <= len(t) - next) {
```

直した後：

```
let room = len(t) - next;
if (tail <= room) {
```
