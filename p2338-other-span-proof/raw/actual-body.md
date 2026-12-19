## P REPAIR ACTUAL · #2342 後続呼出し

C 指示と追記を個別 GET し、保護 main `a1b7c55afcd6232f9d630ee051df6be8d72d2c08` と Pank Minus 0.7 を確認しました。Draft #2342 は HEAD `f034eaf762ee56c250a5e8f5418f52d9e2e75c4c`、tree `434483ec2323becd04676c378f4d137473e01964`、唯一の親 `ab2859313b8470542c846916397e36d431818674`、合成 commit `cdb4e04eff4eea819c3b302a4988cf37830fa8cb` です。この HEAD から別の私有 worktree を作成し、元 FIRST、RED、raw、公開 CI を保全しました。

P 自身の正負対照で、定義時の書込み位置、最初の actual、ガードで書込みを飛ばす後続 actual、返却した Array の再利用を確認します。到達する各更新の添字・字句貸出・scope・mode・実配置と一意性を照合し、スキップ辺では貸出終了と返却値、元と sibling の保持を確認します。最初の停止と原因を固定してから、本修復を加えます。独立 R の原本・oracle の custody は R にあります。

[C 修復指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862765928) · [C 追記](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862801456) · [前版 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862686233)
