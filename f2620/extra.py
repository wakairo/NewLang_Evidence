# 統合版で初めて支えになる所の欠陥（mutu.py が f2596 の53個の後ろに足す。番号は 53 から）
F='src/function_summary_internal.h'; C='src/semantic_check.c'; X_='src/c17_export_internal.h'; M_='src/main.c'
X=[('U名前の無い効果があっても使う',F,'    if (!s->unused && s->effects.unknown)\n        s->unused = "an effect has no name";\n',''),
('U効果が、呼ぶ側の使っている物に当たるかを見ない',F,'!effect_allowed(&probe,','false && !effect_allowed(&probe,'),
('U引数が生きているかを見ない',F,'            refused = "an argument is not live";','            refused = NULL;'),
('Uptrを受ける関数も使う',F,'        if (t.kind != NL_TYPE_REF && t.kind != NL_TYPE_SPAN)\n            return t.kind == NL_TYPE_PTR ? "takes a ptr"','        if (t.kind == NL_TYPE_PTR)\n            continue;\n        if (t.kind != NL_TYPE_REF && t.kind != NL_TYPE_SPAN)\n            return t.kind == NL_TYPE_PTR ? "takes a ptr"'),
('Uほかの持ち主を貸す関数も使う',F,'        if (!lent_data(c, t.target, 0) && !c->types[t.target - 1].foreign)\n','        if (false)\n'),
('U入口の誤りを通す',X_,'        if (!telling)\n            return COPY_CALL_UNSUPPORTED;','        if (!telling)\n            return plan ? COPY_CALL_UNSUPPORTED : COPY_CALL_READY;'),
('U証明していない定義があっても使う',C,'        every = unit->checked[i];','        every = unit->checked[i] || i;'),
('U検査の時に export の入口を見ない',M_,'        if (called_from_c(&call) ? library || check_only','        if (called_from_c(&call) ? library != NULL'),
('Uassertを仮定する時も使う',M_,'        (library || !assume_contracts || !unit_asserts(unit))) {','        (library || !unit_asserts(unit) || assume_contracts)) {'),
('Uくり返しの中のreturnを数えない',C,'    summary_exit(check, expression_id, false);','    if (!check->loop)\n        summary_exit(check, expression_id, false);'),
('U最後の式の出口の大小を2倍に読む',F,'        known->at_most = whole.at_most;','        known->at_most = whole.at_most | whole.at_least;'),
('U範囲の値だけ広げない',F,'    r.ranged &= o->ranged;\n','')]
FIX2={}
