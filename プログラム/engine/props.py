# みんなで使う小物の絵（コードで描く）。どれも乗算済み BGRA を返す。S.prop(props.ramen, x, y, 倍率) のように使う。
import math
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from core import from_pil, font

K = (64, 44, 38, 255)
def _new(w, h, q=2): im = Image.new('RGBA', (w * q, h * q)); return im, ImageDraw.Draw(im), (lambda *p: [v * q for v in p]), q
def _fin(im, w, h): return from_pil(im.resize((w, h), Image.LANCZOS))
def _steam(d, S, q, xs, y0, y1):
    for i, x in enumerate(xs): d.line([S(x + 14 * math.sin(k * 1.3 + i), y0 - (y0 - y1) * k / 7)[0:2] and (S(x + 14 * math.sin(k * 1.3 + i))[0], S(y0 - (y0 - y1) * k / 7)[0]) for k in range(8)], fill=(255, 255, 255, 170), width=9 * q, joint='curve')

@lru_cache(None)
def donut(shot=False, size=420):
    """ドーナツ。shot=True で弾の穴つき"""
    im, d, S, q = _new(size, size); n = size; R = np.random.default_rng(7)
    d.ellipse(S(n * .07, n * .16, n * .93, n * .92), fill=(214, 150, 84, 255), outline=K, width=7 * q); d.ellipse(S(n * .09, n * .1, n * .91, n * .8), fill=(250, 150, 184, 255), outline=K, width=6 * q)
    for _ in range(26):
        a = R.random() * 6.283; r = n * (.2 + .17 * R.random()); x, y = n * .5 + math.cos(a) * r, n * .45 + math.sin(a) * r * .82; b = R.random() * 3.14
        d.line(S(x, y, x + math.cos(b) * n * .035, y + math.sin(b) * n * .035), fill=[(255, 255, 255, 255), (120, 200, 255, 255), (255, 230, 110, 255), (150, 230, 150, 255)][int(R.integers(4))], width=5 * q)
    d.ellipse(S(n * .37, n * .36, n * .63, n * .56), fill=(0, 0, 0, 0), outline=K, width=6 * q)
    if shot:
        cx, cy = n * .74, n * .34; d.ellipse(S(cx - n * .07, cy - n * .07, cx + n * .07, cy + n * .07), fill=(30, 26, 30, 255))
        for i in range(8): a = i * .785 + .3; d.line(S(cx + math.cos(a) * n * .06, cy + math.sin(a) * n * .06, cx + math.cos(a) * n * .13, cy + math.sin(a) * n * .13), fill=(30, 26, 30, 255), width=4 * q)
    return _fin(im, size, size)

@lru_cache(None)
def pudding(size=440):
    """プリン（皿つき）"""
    im, d, S, q = _new(size, size); n = size
    d.ellipse(S(n * .06, n * .66, n * .94, n * .92), fill=(246, 246, 250, 255), outline=K, width=7 * q); d.ellipse(S(n * .16, n * .7, n * .84, n * .86), fill=(226, 230, 240, 255))
    d.polygon(S(n * .3, n * .3, n * .7, n * .3, n * .8, n * .78, n * .2, n * .78), fill=(250, 210, 110, 255)); d.ellipse(S(n * .2, n * .68, n * .8, n * .86), fill=(250, 210, 110, 255), outline=K, width=7 * q)
    d.rectangle(S(n * .24, n * .5, n * .76, n * .76), fill=(250, 210, 110, 255)); d.line(S(n * .3, n * .3, n * .2, n * .78), fill=K, width=7 * q); d.line(S(n * .7, n * .3, n * .8, n * .78), fill=K, width=7 * q)
    d.ellipse(S(n * .29, n * .22, n * .71, n * .38), fill=(150, 84, 40, 255), outline=K, width=7 * q); d.ellipse(S(n * .4, n * .25, n * .56, n * .31), fill=(196, 124, 70, 255))
    d.ellipse(S(n * .44, n * .1, n * .56, n * .22), fill=(236, 50, 60, 255), outline=K, width=5 * q); d.arc(S(n * .46, n * .0, n * .66, n * .16), 180, 280, fill=K, width=4 * q)     # さくらんぼ
    return _fin(im, size, size)

@lru_cache(None)
def pancake(legs=False, size=520):
    """パンケーキ 3 段。legs=True で足が生えて走る"""
    im, d, S, q = _new(size, size); n = size
    if legs:
        for x0, x1 in ((.34, .22), (.62, .78)): d.line(S(n * x0, n * .78, n * x1, n * .95), fill=K, width=12 * q); d.ellipse(S(n * x1 - n * .07, n * .92, n * x1 + n * .05, n * .99), fill=K)
    else: d.ellipse(S(n * .04, n * .72, n * .96, n * .96), fill=(246, 246, 250, 255), outline=K, width=7 * q)
    for i in range(3):
        y = n * (.62 - .14 * i); d.ellipse(S(n * .14, y, n * .86, y + n * .24), fill=(196, 130, 66, 255), outline=K, width=7 * q); d.ellipse(S(n * .14, y - n * .05, n * .86, y + n * .19), fill=(246, 200, 120, 255), outline=K, width=7 * q)
    d.polygon(S(n * .2, n * .3, n * .8, n * .3, n * .86, n * .44, n * .74, n * .5, n * .66, n * .4, n * .52, n * .56, n * .4, n * .42, n * .24, n * .5, n * .14, n * .42), fill=(190, 110, 40, 235))      # シロップ
    d.rounded_rectangle(S(n * .4, n * .2, n * .6, n * .33), 8 * q, fill=(255, 240, 150, 255), outline=K, width=5 * q)
    if legs:
        for x in (.38, .62): d.ellipse(S(n * x - n * .04, n * .46, n * x + n * .04, n * .54), fill=(255, 255, 255, 255), outline=K, width=4 * q); d.ellipse(S(n * x - n * .012, n * .485, n * x + n * .02, n * .52), fill=K)
    return _fin(im, size, size)

@lru_cache(None)
def envelopes(cols='PPPPPPPPPP', w=860):
    """ガチャの封筒 10 枚。B=青 Y=黄 P=ピンク"""
    h = int(w * .52); im, d, S, q = _new(w, h); C = dict(B=((90, 170, 250), (40, 110, 210)), Y=((255, 220, 90), (220, 160, 30)), P=((255, 150, 200), (226, 70, 140)))
    for i, c in enumerate(cols):
        x = w * (.02 + .196 * (i % 5)); y = h * (.04 + .5 * (i // 5)); ww, hh = w * .176, h * .42; a, b = C[c]
        d.rounded_rectangle(S(x, y, x + ww, y + hh), 12 * q, fill=a + (255,), outline=K, width=5 * q); d.polygon(S(x, y + hh * .08, x + ww / 2, y + hh * .56, x + ww, y + hh * .08), fill=b + (255,)); d.line(S(x, y + hh * .08, x + ww / 2, y + hh * .56, x + ww, y + hh * .08), fill=K, width=4 * q)
        d.ellipse(S(x + ww / 2 - 14, y + hh * .5 - 14, x + ww / 2 + 14, y + hh * .5 + 14), fill=(255, 255, 255, 255), outline=K, width=4 * q)
    return _fin(im, w, h)

@lru_cache(None)
def vacuum(size=420):
    """ロボット掃除機"""
    im, d, S, q = _new(size, int(size * .6)); n = size
    d.ellipse(S(n * .04, n * .2, n * .96, n * .56), fill=(30, 32, 40, 255), outline=K, width=7 * q); d.ellipse(S(n * .04, n * .08, n * .96, n * .44), fill=(60, 64, 78, 255), outline=K, width=7 * q)
    d.ellipse(S(n * .3, n * .15, n * .7, n * .33), fill=(40, 42, 54, 255), outline=(110, 116, 136, 255), width=5 * q); d.ellipse(S(n * .46, n * .2, n * .54, n * .26), fill=(90, 236, 130, 255))
    d.rounded_rectangle(S(n * .12, n * .26, n * .26, n * .3), 6 * q, fill=(255, 80, 80, 255)); return _fin(im, size, int(size * .6))

@lru_cache(None)
def scale(broken=False, size=460):
    """体重計。broken=True でつぶれて煙"""
    im, d, S, q = _new(size, int(size * .7)); n = size
    if broken:
        d.polygon(S(n * .06, n * .5, n * .5, n * .6, n * .94, n * .46, n * .9, n * .62, n * .52, n * .68, n * .1, n * .64), fill=(196, 204, 218, 255)); d.line(S(n * .06, n * .5, n * .5, n * .6, n * .94, n * .46, n * .9, n * .62, n * .52, n * .68, n * .1, n * .64, n * .06, n * .5), fill=K, width=6 * q)
        d.line(S(n * .5, n * .6, n * .44, n * .5, n * .56, n * .44, n * .48, n * .36), fill=K, width=5 * q)
        for x, y, r in ((.3, .3, .1), (.5, .18, .13), (.7, .28, .09)): d.ellipse(S(n * (x - r), n * (y - r), n * (x + r), n * (y + r)), fill=(120, 120, 130, 170))
    else:
        d.rounded_rectangle(S(n * .06, n * .34, n * .94, n * .62), 30 * q, fill=(150, 158, 174, 255), outline=K, width=7 * q); d.rounded_rectangle(S(n * .06, n * .28, n * .94, n * .56), 30 * q, fill=(226, 232, 242, 255), outline=K, width=7 * q)
        d.rounded_rectangle(S(n * .36, n * .33, n * .64, n * .45), 8 * q, fill=(30, 40, 36, 255), outline=K, width=4 * q); d.text((n * .5 * q, n * .39 * q), '--.-', font=font(int(n * .08) * q, 'Black'), fill=(120, 255, 160, 255), anchor='mm')
    return _fin(im, size, int(size * .7))

@lru_cache(None)
def trashcan(size=420, eyes=False):
    """ゴミ箱。eyes=True でふたのすき間から目がのぞく"""
    im, d, S, q = _new(size, int(size * 1.25)); n = size
    d.polygon(S(n * .2, n * .34, n * .8, n * .34, n * .72, n * 1.18, n * .28, n * 1.18), fill=(120, 150, 170, 255)); d.line(S(n * .2, n * .34, n * .28, n * 1.18, n * .72, n * 1.18, n * .8, n * .34), fill=K, width=7 * q, joint='curve')
    for x in (.36, .5, .64): d.line(S(n * x, n * .44, n * (x * .86 + .07), n * 1.1), fill=(90, 116, 136, 255), width=6 * q)
    if eyes:
        d.rectangle(S(n * .24, n * .26, n * .76, n * .34), fill=(26, 28, 36, 255))
        for x in (.4, .6): d.ellipse(S(n * x - n * .04, n * .27, n * x + n * .04, n * .33), fill=(255, 120, 140, 255))
    d.rounded_rectangle(S(n * .14, n * (.14 if eyes else .24), n * .86, n * (.26 if eyes else .36)), 14 * q, fill=(150, 180, 200, 255), outline=K, width=7 * q); d.rounded_rectangle(S(n * .42, n * (.06 if eyes else .16), n * .58, n * (.14 if eyes else .24)), 8 * q, fill=(150, 180, 200, 255), outline=K, width=6 * q)
    return _fin(im, size, int(size * 1.25))
def trashcan_eyes(): return trashcan(420, True)

@lru_cache(None)
def heart_bomb(size=420):
    """ハート型の爆弾（導火線つき）"""
    im, d, S, q = _new(size, size); n = size; red = (226, 50, 80, 255)
    d.ellipse(S(n * .12, n * .26, n * .54, n * .66), fill=red, outline=K, width=7 * q); d.ellipse(S(n * .46, n * .26, n * .88, n * .66), fill=red, outline=K, width=7 * q)
    d.polygon(S(n * .15, n * .54, n * .85, n * .54, n * .5, n * .94), fill=red); d.line(S(n * .16, n * .56, n * .5, n * .94, n * .84, n * .56), fill=K, width=7 * q, joint='curve'); d.ellipse(S(n * .24, n * .34, n * .76, n * .62), fill=red)
    d.ellipse(S(n * .22, n * .34, n * .36, n * .46), fill=(255, 170, 190, 255)); d.rectangle(S(n * .45, n * .2, n * .55, n * .3), fill=(70, 70, 84, 255), outline=K, width=5 * q)
    d.line(S(n * .5, n * .2, n * .56, n * .1, n * .66, n * .08), fill=(120, 90, 60, 255), width=6 * q, joint='curve')
    for i in range(8): a = i * .785; d.line(S(n * .68 + math.cos(a) * n * .03, n * .07 + math.sin(a) * n * .03, n * .68 + math.cos(a) * n * .08, n * .07 + math.sin(a) * n * .08), fill=(255, 210, 60, 255), width=5 * q)
    return _fin(im, size, size)

@lru_cache(None)
def fish(size=460):
    """魚（釣ったもの）"""
    im, d, S, q = _new(size, int(size * .55)); n = size
    d.polygon(S(n * .78, n * .27, n * .98, n * .1, n * .98, n * .46), fill=(120, 170, 210, 255)); d.line(S(n * .78, n * .27, n * .98, n * .1, n * .98, n * .46, n * .78, n * .27), fill=K, width=6 * q)
    d.ellipse(S(n * .04, n * .08, n * .84, n * .48), fill=(150, 200, 232, 255), outline=K, width=7 * q); d.chord(S(n * .04, n * .08, n * .84, n * .48), 20, 160, fill=(236, 244, 250, 255))
    d.arc(S(n * .04, n * .08, n * .84, n * .48), 0, 360, fill=K, width=7 * q); d.ellipse(S(n * .14, n * .2, n * .22, n * .28), fill=(255, 255, 255, 255), outline=K, width=4 * q); d.ellipse(S(n * .165, n * .225, n * .2, n * .26), fill=K)
    d.arc(S(n * .2, n * .14, n * .36, n * .44), 290, 70, fill=K, width=5 * q)
    return _fin(im, size, int(size * .55))

@lru_cache(None)
def ramen(size=560):
    """ラーメンどんぶり"""
    im, d, S, q = _new(size, size); n = size
    _steam(d, S, q, (n * .34, n * .5, n * .66), n * .3, n * .04)
    d.chord(S(n * .07, n * .1, n * .93, n * .98), 0, 180, fill=(206, 52, 46, 255), outline=K, width=7 * q)                       # 器
    d.rectangle(S(n * .3, n * .9, n * .7, n * .96), fill=(170, 40, 36, 255), outline=K, width=6 * q)
    d.ellipse(S(n * .05, n * .36, n * .95, n * .66), fill=(246, 244, 238, 255), outline=K, width=7 * q); d.ellipse(S(n * .1, n * .39, n * .9, n * .63), fill=(226, 164, 86, 255), outline=K, width=4 * q)   # ふちとスープ
    for i in range(7): d.arc(S(n * (.2 + .05 * i), n * .4, n * (.56 + .05 * i), n * .62), 190 + i * 9, 330 + i * 5, fill=(250, 226, 150, 255), width=5 * q)   # 麺
    d.ellipse(S(n * .2, n * .42, n * .42, n * .56), fill=(204, 128, 96, 255), outline=K, width=4 * q); d.ellipse(S(n * .25, n * .45, n * .37, n * .53), fill=(226, 160, 126, 255))        # チャーシュー
    d.ellipse(S(n * .56, n * .41, n * .7, n * .51), fill=(255, 255, 255, 255), outline=K, width=4 * q); d.arc(S(n * .59, n * .43, n * .67, n * .49), 0, 300, fill=(240, 110, 150, 255), width=4 * q)   # なると
    d.ellipse(S(n * .44, n * .48, n * .6, n * .6), fill=(255, 250, 235, 255), outline=K, width=4 * q); d.ellipse(S(n * .48, n * .51, n * .56, n * .57), fill=(250, 180, 60, 255))        # 味玉
    d.polygon(S(n * .7, n * .3, n * .84, n * .32, n * .82, n * .56, n * .7, n * .54), fill=(40, 56, 48, 255), outline=K)                                                           # のり
    for x, y in ((.36, .58), (.4, .6), (.63, .56), (.3, .56), (.52, .44)): d.ellipse(S(n * x, n * y, n * x + n * .03, n * y + n * .022), fill=(110, 190, 90, 255))
    return _fin(im, size, size)

@lru_cache(None)
def cat(sleep=False, size=380):
    """白い猫（赤いリボン）。sleep=True で目を閉じる"""
    im, d, S, q = _new(size, size); n = size; Wc = (252, 252, 250, 255); P = (250, 170, 185, 255); R = (226, 60, 70, 255)
    d.arc(S(n * .542, n * .482, n * .978, n * .948), -70, 95, fill=K, width=int(n * .096) * q); d.arc(S(n * .56, n * .50, n * .96, n * .93), -67, 92, fill=Wc, width=int(n * .06) * q)
    d.ellipse(S(n * .22, n * .46, n * .78, n * .97), fill=Wc, outline=K, width=6 * q)
    for sx in (-1, 1):
        c = n * .5; e = [c + sx * n * .27, n * .31, c + sx * n * .25, n * .05, c + sx * n * .07, n * .19]; d.polygon(S(*e), fill=Wc); d.line(S(*(e + e[:2])), fill=K, width=6 * q, joint='curve')
        d.polygon(S(c + sx * n * .225, n * .25, c + sx * n * .225, n * .12, c + sx * n * .12, n * .2), fill=P)
    d.ellipse(S(n * .2, n * .15, n * .8, n * .63), fill=Wc, outline=K, width=6 * q)
    for sx in (-1, 1):
        ex = n * .5 + sx * n * .13
        if sleep: d.arc(S(ex - n * .055, n * .36, ex + n * .055, n * .44), 0, 180, fill=K, width=5 * q)
        else: d.ellipse(S(ex - n * .04, n * .33, ex + n * .04, n * .44), fill=(70, 130, 190, 255), outline=K, width=4 * q); d.ellipse(S(ex - n * .018, n * .35, ex + n * .006, n * .385), fill=(255, 255, 255, 255))
        d.arc(S(n * .5 - n * .06 + (sx - 1) * n * .0 + (0 if sx < 0 else n * .06) - (n * .0), n * .455, n * .5 + (0 if sx < 0 else n * .06) + (n * .0 if sx > 0 else 0), n * .515), 0, 180, fill=K, width=4 * q)
        for k in (-1, 0, 1): d.line(S(n * .5 + sx * n * .2, n * .47 + k * n * .012, n * .5 + sx * n * .37, n * .45 + k * n * .04), fill=K, width=3 * q)
    d.polygon(S(n * .48, n * .445, n * .52, n * .445, n * .5, n * .47), fill=P, outline=K)
    for sx in (-1, 1): d.polygon(S(n * .5, n * .665, n * .5 + sx * n * .13, n * .61, n * .5 + sx * n * .13, n * .72), fill=R, outline=K)
    d.ellipse(S(n * .47, n * .635, n * .53, n * .695), fill=R, outline=K, width=3 * q)
    return _fin(im, size, size)
def cat_sleep(): return cat(True)
