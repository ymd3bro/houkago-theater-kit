# 見本 4（横型・ゲームの素材を使う）
#   5 人の会話・幕の札・曲の切りかえ・ゲームの効果音・色調（g=）を使う見本。素材がない PC でも最後まで作れる。
#   作り方:  作る.bat l02
from kit import *

S = Long('L02', 'アビドス、日直を決める', bgm='Theme_04_Lovely Picnic', lines=['アビドス、日直を決める'], tag='見本 4', hook='生徒は 5 人。日直も 5 人')

def show(fn, *args, x=960, y=390, sc=1.0):
    """小物を出しっぱなしにする。返ってきた関数を呼ぶと、そこで消える"""
    S.prop(fn, x, y, sc, dur=600, bob=False, args=args); a = S.fxs[-1][2]; t0 = S.t
    return lambda: a.update(dur=max(.3, S.t - t0))
ALL = ('ayane', 'serika', 'shiroko', 'nonomi', 'hoshino')

# ---- 第 1 部
S.bg('BG_AbydosCouncilRoom', place='アビドス 対策委員会室')
S.se('SE_SchoolBell_01', .5)                                   # ゲームの効果音（SE_〜）
S.on('ayane', 'serika', 'shiroko')
S.say('ayane', 'みなさん、大変です。教室の黒板の日付が、三週間前のままでした', ex='panic')
S.say('serika', 'それ、だれも日直をやってないってことじゃない！', ex='surp')
S.say('shiroko', 'ん。日直という仕組みが、そもそもなかった', ex='n')
S.say('ayane', 'というわけで、今日から当番表を作ります。5人で、月曜から金曜までです', ex='talk')
S.on(*ALL)                                                     # 5 人にふやす（6 人まで並べられる）
S.say('nonomi', '日直の人には、私がおやつを用意しますね☆', ex='happy', emote='♪')
S.say('hoshino', 'うへ〜、おじさんは、寝ながらでもできる日がいいなぁ', ex='yawn')
S.say('serika', 'そんな日、ないわよ！ 私だってバイトがあるんだから、朝は無理！', ex='angry', emote='怒')
S.say('shiroko', '日直の仕事に「銀行の下見」を足してもいい？', ex='talk')
S.say('ayane', 'だめです', ex='frown')
S.say('shiroko', 'ん。残念', ex='n', face=dict(serika='frown', ayane='n'))
S.on(); S.se('SE_Write_01')                                    # 全員を下げて、真ん中にカードを出す
S.prop(card, 960, 400, 1.0, dur=4.2, args=('日直の当番表', ('月　シロコ', '火　セリカ', '水　ホシノ', '木　ノノミ', '金　アヤネ')))
S.narr('こうして、アビドスに当番表ができた。', dur=3.6)

# ---- 第 2 部
S.chapter('一週間後', '第 2 部')
S.bg('BG_AbydosCouncilRoom', place='一週間後の放課後', g=G(1.0, (1.08, .93, .84)))      # g = 色調（彩度, RGB の倍率）。同じ背景を夕方の色にする
S.bgm('Theme_06_Funky Road', .7)                               # 曲を変える
S.on('ayane', 'hoshino', apart=True)                           # 2 人を左右に離す（真ん中にカードを出すとき）
S.say('ayane', '一週間たちました。みなさんの日直日誌を、確認します', ex='talk', face=dict(hoshino='n'))
hide = show(card, '日直日誌', ('月　シロコ「異常なし。走った」', '火　セリカ「バイトで早退」', '水　ホシノ「ねてた」', '木　ノノミ「おやつがおいしかったです」', ('金　アヤネ「全員ぶんの書き直し」', (226, 44, 60))))
S.say('hoshino', 'うへ〜、みんな、ちゃんと書いてるねぇ', ex='smile')
S.say('ayane', '……ホシノ先輩。水曜の「ねてた」は、日誌とは言いません', ex='frown')
hide()
S.say('ayane', '結局、金曜に私が全部書き直してるじゃないですか！', ex='shout', shout=True)
S.say('hoshino', 'アヤネちゃんは、えらいねぇ。おじさん、感心しちゃうよ', ex='happy')
S.say('ayane', 'ほめても、水曜の「ねてた」は消えませんからね', ex='frown', face=dict(hoshino='xd'))
S.on(*ALL)
S.choice('来週は、私も日直に入るよ')
S.say('ayane', '先生……！ ありがとうございます！', ex='happy', emote='☆')
S.say('serika', '言っとくけど、日誌は読める字で書いてよね、先生', ex='smile')
S.say('nonomi', 'では、先生のおやつも用意しますね☆', ex='smile')
S.say('hoshino', 'じゃあ、おじさんの水曜は、先生にゆずるよ〜', ex='wink')
S.say('ayane', 'ゆずれません！', ex='shout', slam='ゆずれません')
S.end()

KEY, OUT, tl, frame = S.export()
