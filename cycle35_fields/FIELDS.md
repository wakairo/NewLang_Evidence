# 所有者の状態の一覧（P本線、コードから、main `755ffe8b`）

ほかのTrackの一覧は、これを書き終えるまで見ていない。欄は `NLSemanticValueView`、`NLSemanticPlaceView`、`NLRawRegionEntry` と世界の表の全部の欄から、処理はそれらへ書く関数の全部から拾った。例は `fields.py`（1人の所有者 × 受け渡しの8通り × 欄を1つだけ変える）と `pairs.py`（所有者と、その外の物との関係）で流した。

**後で分かった事**：この表には、くり返しから出る時（`break` の後）の行が無く、mainの誤受理 #2693 を見落とした。次に作る時は、「入る時、次の周、出る時」の3つに分ける。表は開始の版の物で、直した後の作りは `track-p-memo` の第35回の本線の節にある。

道具：`fields.py`、`pairs.py`（欄ごとの正しい例と誤りの例）、`hrand.py`（`HeapArray` のくり返しの乱数）、`deep.py`（入れ子の段）、`nestrand.py`（入れ子の乱数）、`same_members.py`（持ち主の隣の数。`--local` は関数の中で確保する形）。

## 1. 所有者を作る・合わせる・替える・返す処理

| 記号 | 処理 | 関数 | 所有者の番号 |
| --- | --- | --- | --- |
| 作 | 確保、初期化、Domainの作成、組立て | `primitive`、`nl_raw_apply`、`nl_raw_start_root`、`aggregate`、`sum_constructor`、`try_heap_array`、`nl_allocated_grant`（確保の `match`） | 新しい |
| 仮 | 関数の仮引数を、定義の検査のために置く | `check_definition_path`、`unknown_owner_product`、`custody_model_payload`、`model_shared_owner`、`match_definition_allocation`、`learn_governor` | 仮の番号。呼出しごとに実物で検査し直す |
| 選 | `if`、`match`、確保の `match`、`break`、`return`、関数の末尾の合流 | 取り出し `take_selected_owners`、発行 `issue_selected_owner`／`issue_selected_sum`、残りは `join_owner_exits`／`join_break_owners`／`source_if_edges`／`join_arm_edges` | 全部の辺が同じ `Allocation` なら前の番号。違えば新しい |
| 替 | くり返しの仮引数の取替え | 入口 `enter_replaced_owner` → `issue_whole_owner`、`continue` `project_replaced_owners`、中身の合流 `enter_iteration`／`join_copy_changes` | 新しい。`continue` では、仮引数の番号へ読み替える |
| 保 | くり返しで同じ所有者を組み直すだけ | `nl_control_same_owner_product`、`freshen_owner_copy_fields`、`exit_owner_product` | 前の番号 |
| 別 | 実際とは違う直和の腕を、仮に置く | `function_arm`（`issue_whole_owner` を使う）、`enter_optional_custody`、`alternative_payload` | 新しい。結果は外へ出さない |
| 終 | 終える、返す | `primitive`（`take`／`destroy`／`finalize_domain`）、`nl_raw_apply`（`erase_slot`／`deallocate`）、`release_heap`、`end_returned_owners`、`nl_raw_forget_root`、`nl_raw_return_to_entry` | 失効 |
| 配 | `HeapArray` の合流 | `join_copy_packages` → `join_bounds`、`keep_common_length`。中の配列の入替えは `primitive`（`replace`／`swap`） | 値の番号だけ。場所も `Allocation` も持たない |

「選」と「替」に入る前に、どの辺の所有者も `nl_owner_package_relations` を通る。ここで root が生きていて `Allocation` の領域の先頭から末尾までをちょうど占め、領域が読み書きでき、Domainが生きてrootを治め、`ptr` で読めることを、**等しさで** 確かめる。だから発行の時に決め打ちしてよいのは、ここで等しさを確かめた欄だけである。#2684 は、確かめていない「書ける」を決め打ちした誤りだった。

## 2. 欄ごとの表

「選」「替」の列は、そこで何を書くか。**太字** は決め打ちで、理由を「決め打ち・分からない時」に書く。例の名前は `fields.py`／`pairs.py` の行の名前。

| 欄 | 由来 | 維持・更新・失効 | 選 | 替（入口／全部の `continue`） | 決め打ち・分からない時 | 正しい例／誤りの例 |
| --- | --- | --- | --- | --- | --- | --- |
| `ptr` の先（place、incarnation、provenance） | 作 | 移しても同じ。終えると失効 | 1人なら前の番号、違えば新しい root。古い番号は、どの辺かが終えていれば失効 | 新しい root。`continue` で渡した物は仮引数の root に読み替え、前の所有者を指す `ptr` は全部「先が分からない」にする | 先が分からない `ptr` は読めない | `root new ptr`／`root old ptr`、`ptr beside old` |
| 読む権利（readable） | 作。領域の権利 | `ptr` に付く | 全部の辺の「かつ」 | **読める** | `nl_owner_package_relations` が readable を求めるので、読めない所有者は来ない | `rights.py` の読むだけの行 |
| 書く権利（writable） | 作。`ptr_from_ref` は元の貸出しの権利 | 同上 | 全部の辺の「かつ」 | 入口と全部の `continue` の「かつ」。後の周で「読むだけ」が来たら、入口からやり直す | 「別」の腕では **書ける**。実際には来ない腕で、結果を外へ出さない | `rights.py`（`y` は通り、`z` は断る） |
| 確保の同一性（`allocation_region`、`definition_allocation`） | 確保 | 移しても同じ。`deallocate` で失効 | 1人かどうかを、この番号で決める。違えば新しい領域と新しい `Allocation` を組で作る | 同じ | 「仮」では、最初に使った時に仮の領域と結ぶ。ほかの積の部品が混じっていれば結ばない | `alloc right`、`taken apart`／`allocs swapped`、`ptrs swapped` |
| 領域（大きさ、揃え、読み書き、先頭の番地、どこに何があるか） | 確保 | 書く、消す、解放 | **大きさと揃えは型から、読み書きできる、番地は不明、全部が root** | 同じ | 大きさ、読み書き、root が全部を占めることは等しさで確認ずみ。揃えは型の分まで弱める。番地は不明へ弱める | 上と同じ |
| root の生存と責務（live、carrier） | 作 | 終えると失効 | 渡す人の分は結果が持つ。ほかの人の分は、残りの世界の合流で一致を求める | 受け取った人を、終えるか渡すまで `continue` できない（`P5-SCOPE-OBLIGATION`）。入口に戻す時は、入口の世界の記録から戻す | 一致しなければ断る | `alloc right`／`ends none`、`ends twice`、`result kept`、`result twice`、`same twice`、`one dropped` |
| Domain の番号と生存 | `lifetime_domain()` | `finalize_domain` で失効 | 中に持つ：新しい Domain。外にある：全部の辺で同じ番号を求める | 同じ。外の Domain は入口の番号と同じことを求める | 「仮」では、呼ぶ側に確かめる条件にする | `outer domain same`、`loop outer domain same`／`domains swapped`、`outer domain other`、`loop outer domain other`、`outer domain ended first` |
| Domain がほかの root も治めること（`governing_domain`） | `initialize` | root が終わるまで | 残りの世界の検査で断る | `governs_other_root` で断る | 断る | `domain of two roots, kept`／`… other`、`… loop` |
| 貸出し（scope の active、parent、`parent_authority`、`occurrence_dependency`） | `loan_*` | 貸出しの終わりまで | 新しい所有者には **貸出しなし** | 同じ | 貸した物は移せないので、渡す所有者に貸出しは残らない。貸出しの中のくり返しでは取替えを断る | `root new ptr`／`loan over` |
| 中身（`current_value`、`current_fact`） | `initialize`、`store` | 書くと更新 | 全部の辺が示す事だけを `join_copy_packages` で合わせる。1人なら、変わった所だけ合わせる | 入口の中身から始め、`continue` の中身と合わせて、変わらなくなるまで検査し直す | 型のほかは分からない値 | `contents right`、`kept contents right`／`contents wrong`、`swap contents wrong` |
| 中身のリンク（`references`） | 書いた値 | 先が終わると失効 | 辺の数だけ候補を残す。1つの辺だけにある先は「分からない」 | 先が全部の周で同じ時だけ残す。取り替えた所有者を指す物は「分からない」 | 読めない | `link right`、`link dead unread`／`link dead` |
| 所有者の中の、ほかのCopyの値 | 組立て | 移しても同じ | 全部の辺が示す事を合わせる | **分からない値**（全部の `continue` で同じ値でも捨てる） | 安全だが、情報を捨て過ぎる。→ 3節の1 | `member right`（`continue` の2つの行だけ断る）／`member wrong` |
| 直和の札（`variant`、`absent_variants`、`payload_bounds`） | 構成子、`match` | `match` で1つに決まる | 来る札の「または」。中身のある札ごとに合わせる | 入口と全部の `continue` の「または」。増えたら入口からやり直す | 来ない札の腕も、正しい文であることを求める | `tag dropped right`／`tag dropped wrong`、`tag made wrong` |
| 長さ（`length_value`） | `try_heap_array` の引数 | 配列の値に付く。書いても同じ、入替えで替わる | 分かれる前からの同じ値なら、その値。違えば、全部の辺が示す範囲 | **くり返しの仮引数にはまだ入らない**。→ 3節の2 | `new_value` が、1つの分からない長さを必ず付ける。長さの無い配列は作れない | `heap if same length`、`heap break same`／`heap if other length`、`heap break other` |
| 値どうしの依存（`dependencies`、`value_dependencies`） | 参照を含む式 | 値に付く | **依存なし** | 同じ | 依存があれば `nl_owner_package_relations` と直和の検査が断る | `loan over` |
| 場所の印（`implicit_local`、`stand_in`、`unreached`、どの事実から残ったかの `kept_from`・`kept_at`） | 束縛、仮の root | 場所に付く | **どれも無し** | 同じ | root は独立の確保なので、局所の印は付かない。来ない腕で仮に置いた root は `Allocation` を伴わず、所有者として渡せない | `taken apart` |
| 生のバイトの記録（`written`、intervals） | 書く操作 | 領域に付く | **全部が root、記録なし** | 同じ | root が領域の全部を占めることは確認ずみ。終えた後は「分からないバイト」 | `alloc right` |
| 仮引数どうし、所有者と外の値の関係 | 検査が見つける | 値の番号に付く | 番号が新しくなるので消える | 同じ | 断る（仕様 §34.9 の下限の外） | `ptr beside kept`／`ptr beside old`。`ptr beside new` と `swap contents right` は、正しいが断る |

## 3. 見つけた事

1. **くり返しの取替えは、所有者の中のほかのCopyの値を捨て過ぎる。** 入口でも全部の `continue` でも5以上の数が、くり返しの中と後で「分からない数」になる（`member right` の `continue` と `loop fn`）。誤って受理はしない。`HeapArray` を `{ data, used }` の積で運ぶ時、`used` が同じ目にあうので、中身と同じく合わせるように直す。
2. **`HeapArray` の行で要る欄は、長さと、ほかのCopyの値と、責務の3つだけ。** root、`Allocation`、Domain、領域、貸出しの欄は、`HeapArray` の値には無い（貸出しは束縛の場所に付く）。書く権利は「いつも読み書きできる」：全要素が生きていて、型に読むだけの物が無いから。
   - 長さ：入口と全部の `continue` が示す範囲の合流。全部が同じ1つの値の時だけ、その値のまま。**古い長さの番号を次の周へ持ち越してはいけない。**
   - 責務：受け取った配列を、解放するか渡すまで `continue` できない。
3. 誤りの例は、`fields.py` の12種類 × 8通りと `pairs.py` の全部で、受理した物は0本。

## 4. 流し方

```
python3 fields.py NEWLANGC     # 1行に、受け渡しの8通り
python3 pairs.py NEWLANGC      # <<<<< は、正しいのに断る物
```

`rights.py` は、コンパイラの `tests/p2657/rights.py`。

---
_Generated by [Claude Code](https://claude.ai/code)_
