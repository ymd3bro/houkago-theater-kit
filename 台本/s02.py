# 見本 3（縦型・ゲームの素材を使う）
#   ゲームの背景・立ち絵・曲を使う見本。素材がない PC でも最後まで作れる（背景は紺色、キャラは声だけ、曲は無音になる）。
#   素材の入れ方は README の「声とゲームの素材を足す」。名前の一覧は  作る.bat list bg / bgm / se / chars
#   作り方:  作る.bat s02
from kit import *

S = Short('S02', 'しりとりは終わらない', bgm='Theme_03_Mischievous Step', lines=['しりとりは', '終わらない'], tag='見本 3', hook='「ん」がついても、負けじゃない？')

S.bg('BG_GameDevRoom', place='ゲーム開発部 部室')          # ゲームの背景（BG_〜）
S.on('momoi', 'midori', 'aris')                            # 舞台に出すキャラ（左から）。名前は engine\cast.py の台帳のもの
S.say('momoi', 'ひまだし、しりとりしよう！\n負けた人が、おやつ係ね', ex='smile')          # ex = 表情（台帳にある名前）
S.say('midori', 'いいけど……お姉ちゃん、\nすぐ「ん」で終わるじゃん', ex='frown')
S.say('aris', 'アリス、しりとりのルールを\n理解しました！', ex='smile', emote='♪')
S.say('momoi', 'じゃあ私から。「ゲーム」！', ex='laugh')
S.say('midori', '「ムービー」', ex='n')
S.say('aris', '「イベント」！', ex='talk')
S.say('momoi', '「トロフィー」！', ex='smile')
S.say('midori', '「イージーモード」', ex='smile')
S.say('aris', '「ドラゴン」！', ex='shout', slam='ん')
S.say('midori', '……アリスちゃん、\n「ん」がついたよ', ex='worry', face=dict(momoi='shock'))     # face = ほかの人の表情も変える
S.say('aris', 'いいえ。ドラゴンは、たおすと\n「ドラゴンのうろこ」を落とします', ex='smile', close=True)   # close = 顔に寄る
S.say('aris', 'しりとりは、まだ続きます！', ex='shout', emote='☆')
S.say('momoi', 'ドロップアイテムで延長するの、\nアリなの！？', ex='shout', shout=True)               # shout = 叫び（寄り＋集中線＋ゆれ）
S.say('midori', 'ナシだよ', ex='frown', face=dict(momoi='pout', aris='n'))
S.narr('おやつ係は、決まらなかった。')
S.end()

KEY, OUT, tl, frame = S.export()
