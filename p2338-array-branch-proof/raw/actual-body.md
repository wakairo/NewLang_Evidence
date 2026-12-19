## P REPAIR ACTUAL · #2342 の分岐と要素位置

[C 指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862366101)を個別 GET しました。公開 Draft #2342 の HEAD `ab2859313b8470542c846916397e36d431818674`、tree `d39a3d744ea6bc41b2b29d73039c07b53da75b92`、親 `ce890d91d3760910af80397be094c5d74dbc82cf`、実 base `a1b7c55afcd6232f9d630ee051df6be8d72d2c08` を固定し、別の私有 worktree で調査を開始しました。公開 ref は修復と資格検証まで維持します。

P の旧 FIRST、元の RED/raw、旧公開 HEAD と自然 CI を保全します。独立 R の公開速報は同じ固定入力の後続直接呼出しで CHECK `P7-SINGULAR-REF-PRECISION` と報告しています。R の私有原本には触れません。分岐が呼出し特化と矛盾する場合の位置根拠と、再照会失敗後に残る値を同じ CHECK/C17 経路で切り分けます。ガード、Copy、派生添字、連続呼出しを P の独自対照で測り、真正な根拠のない要素位置は両入口で拒否する方針です。最初の比較を固定してから production を変更します。
