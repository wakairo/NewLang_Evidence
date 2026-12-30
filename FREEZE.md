# 第27回 F 事前固定

C RELEASE #2270 comment 8209786266。固定main c7881021ab61c7154c15f9a3f8b850da4ad28a8e、tree 02e6e31ea512f666b2e17df03bad03e519205e39。

移転元の同じcarrierへのread loan内でwhole moveする二本と、loanが閉じてから移す二本を比較する。元typed rootの値73と元Allocation／Domainを保持して一度解放する。別のCopy rootのloan内で移す対照も含める。

二つの正規pre-slot grantを真偽の辺で選び、他方を解放して透明なforwardへ渡す。正常tailとReturnの両方を測る。成功値87、実確保解放の番号、各確保失敗を照合する。読取りobserverは、通常CHECKが作った不変artifactの所属world・辺・実call・actual／formal／resultを既存関係APIで照合する。人工artifactは作らない。旧#2201 exact 12はNOT_RUN。

## 貸出し入力の追加固定

初回の4本は `read(r@link)` の段階で `HEAP-LINK-READ-PROFILE` に停止した。診断と原本は初回コミット・ログに保存する。loanの字句scope自体を対象にするため、この不要なptr fieldの読取りを除いた4本を再固定する。loanを開いている間の元carrierの移転と、そのscopeを閉じた直後の移転の予測は維持する。

## 同じ数値IDを持つ別辺

両方の腕で同じ実grantを同じforwardへ渡す対照を追加した。二つの真正なIF腕は別のworldに属し、結果の数値IDが一致しても、所属armを入れ替えた読取り照会は拒否されると予測する。

## 各到達辺の実callを直接観測する対照

合流後のforwardだけを読む場合、true版とfalse版の保存済み履歴で同じ代表packageが見えた。各辺のactual／formal／resultを直接測るため、左右の真正なIF腕それぞれに元のgrantを引数とするforwardを一つずつ置く。両版で同じ二つの腕を別のworldとして読み、実行時には真偽に従って解放順が変わると予測する。
