# M（Pの守りの一覧）へ足す、組で外す物。(名前, [(ファイル, 前, 後)…])
_=dict((m[0],m[1:]) for m in M)
def _p(*n): return ('＋'.join(n),[_[x] for x in n])
TWICE=('entry_premise_internal.h','if (s && root_again(c, s, c->places[place - 1].named, place, false))','if (false && root_again(c, s, c->places[place - 1].named, place, false))')
CTW=('carried_premise_internal.h','return door(DOOR_CARRY_TWICE) &&','return false && door(DOOR_CARRY_TWICE) &&')
M+=[_p('carry meet off','show meet off'),_p('carry domains off','show domains off'),_p('carry arguments off','show arguments off'),
 ('carried_meet＋2度たどる',[_['carried_meet off'],TWICE]),('carried_meet＋2度たどる2つ',[_['carried_meet off'],TWICE,CTW]),('2度たどる（記録）',[TWICE]),('2度たどる（運ぶ）',[CTW]),('2度たどる2つ',[TWICE,CTW]),
 ('根の照合3つ',[_['carried_meet off'],_['carry meet off'],_['show meet off']]),('根の照合3つ＋2度たどる2つ',[_['carried_meet off'],_['carry meet off'],_['show meet off'],TWICE,CTW]),
 _p('broken off','carry meet off')]
