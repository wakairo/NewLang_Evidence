# 第27回 Track F 追加5差分の事前固定

比較は #2557 のC RELEASE 8210564611、8210720075、8210773616、版は identity.tsv。固定原本とMの対照を保持し、別に各差分の独立正負対照を固定した。CHECK/C17の食い違いを示す公開原本は入口だけを測る。Mが期待83／9を修正した対照と、独立の実値197／9対照は、両方の実条件と確保失敗で実行する。成功時・OOM時の解放順は実確保番号で照合する。

- code は07、実行時に選ぶ失敗番号、直接MATCH、失敗payloadの型・tag、元ownerの終了。
- refuse は13、原本の入口と修正対照、実条件で元ownerの返却／終端、別rootの責務、二重処理・drop。
- loop は04、通常継続・Break・Return、各反復の確保失敗、外側の実rootとloan、終了しないContinue。
- copy は12、実owner formalの中間・末尾、Copy実引数と実型、成功・空、型・位置・終了漏れ。
- early は08／16、確保前のReturn、確保後の終了と早期Return、通常tail、OOM、外側の実ownerとloan、未終了のgrant。
