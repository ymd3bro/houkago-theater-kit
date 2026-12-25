# チャット画面だけで進む回の道具（L90 など）。画面は自分で描いた、一般的なメッセージアプリふうのもの。
#   C = Chat(S, 'グループ名', '5人'); C.show(); C.msg('maki', '本文', ex='smile'); C.sys('…が参加しました'); C.toast('通知', '本文'); C.hide()
#   最後に  KEY, OUT, tl, frame = S.export(); frame = C.wrap(frame)
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw
from kit import *
import core

Q = 2
TINT = [(226, 236, 250), (250, 232, 226), (230, 246, 232), (246, 240, 220), (238, 230, 248), (224, 244, 246)]

@lru_cache(None)
def avatar(who, ex, d=92):
    """立ち絵の顔を丸く切りぬいたアイコン"""
    use(who); n = d * Q; c = np.empty((n, n, 3), np.uint8); c[:] = TINT[sum(map(ord, who)) % len(TINT)][::-1]; e = CAST[who].get('ex', {})
    if CAST[who].get('doodle'): pass
    else: sprite(c, who, e.get(ex, e.get('n', '00')), n / 2, n * .54, F=n * .40)
    im = Image.fromarray(np.ascontiguousarray(c[..., ::-1])).convert('RGBA'); m = Image.new('L', (n, n), 0); ImageDraw.Draw(m).ellipse([2, 2, n - 3, n - 3], fill=255); im.putalpha(m)
    ImageDraw.Draw(im).ellipse([2, 2, n - 3, n - 3], outline=(255, 255, 255, 255), width=3 * Q)
    return from_pil(im.resize((d, d), Image.LANCZOS))

def _wrap(tx, f, maxw):
    out = []
    for para in tx.split('\n'):
        cur = ''
        for ch in para:
            if f.getlength(cur + ch) > maxw and cur and ch not in core.NG:
                k = len(cur)
                while k > 1 and (cur[k - 1] in '「『（' or (cur[k - 1].isdigit() and not ch.isdigit() and len(cur) - k < 4)): k -= 1      # 行末に「 や数字だけ残さない
                out.append(cur[:k]); cur = cur[k:] + ch
            else: cur += ch
        out.append(cur)
    return out

@lru_cache(None)
def bubble(tx, mine=False, size=38, maxw=660, col=None):
    """吹き出し 1 つ（乗算済み BGRA）"""
    f = font(size * Q, 'Bold'); ls = _wrap(tx, f, maxw * Q); lh = int(size * 1.42) * Q; w = int(max(f.getlength(l) for l in ls)) + 56 * Q; h = lh * len(ls) + 30 * Q
    im = Image.new('RGBA', (w + 8 * Q, h + 8 * Q)); d = ImageDraw.Draw(im); fill = col or ((58, 124, 230) if mine else (255, 255, 255)); fg = (255, 255, 255) if (mine or col) else (36, 44, 66)
    d.rounded_rectangle([4 * Q, 6 * Q, 4 * Q + w, 6 * Q + h], 28 * Q, fill=(20, 30, 60, 46))
    d.rounded_rectangle([4 * Q, 2 * Q, 4 * Q + w, 2 * Q + h], 28 * Q, fill=fill + (255,), outline=None if (mine or col) else (204, 212, 228, 255), width=2 * Q)
    for i, l in enumerate(ls): d.text((4 * Q + 28 * Q, 2 * Q + 15 * Q + lh * i + lh / 2 - 3 * Q), l, font=f, fill=fg + (255,), anchor='lm')
    return from_pil(im.resize((im.width // Q, im.height // Q), Image.LANCZOS))

@lru_cache(None)
def small(tx, size=24, col=(120, 130, 150), wt='Bold'):
    f = font(size * Q, wt); w = int(f.getlength(tx)) + 8 * Q; im = Image.new('RGBA', (w, int(size * 1.5) * Q)); ImageDraw.Draw(im).text((4 * Q, im.height / 2), tx, font=f, fill=col + (255,), anchor='lm')
    return from_pil(im.resize((im.width // Q, im.height // Q), Image.LANCZOS))

@lru_cache(None)
def pill(tx, size=26, bg=(214, 220, 232), fg=(84, 94, 116)):
    f = font(size * Q, 'Bold'); w = int(f.getlength(tx)) + 48 * Q; h = int(size * 1.8) * Q; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg + (255,)); d.text((w / 2, h / 2 - 2 * Q), tx, font=f, fill=fg + (255,), anchor='mm')
    return from_pil(im.resize((im.width // Q, im.height // Q), Image.LANCZOS))

@lru_cache(None)
def panel(w, h, head, col):
    """画面の土台（影つきの角丸の板＋上の帯）"""
    m = 40; im = Image.new('RGBA', ((w + 2 * m) * Q, (h + 2 * m) * Q)); d = ImageDraw.Draw(im); d.rounded_rectangle([m * Q, (m + 14) * Q, (m + w) * Q, (m + h + 14) * Q], 38 * Q, fill=(0, 0, 0, 170))
    from PIL import ImageFilter
    im = im.filter(ImageFilter.GaussianBlur(14 * Q)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([m * Q, m * Q, (m + w) * Q, (m + h) * Q], 38 * Q, fill=(236, 240, 247, 255), outline=(30, 36, 54, 255), width=5 * Q)
    d.rounded_rectangle([m * Q, m * Q, (m + w) * Q, (m + head) * Q], 38 * Q, fill=col + (255,), outline=(30, 36, 54, 255), width=5 * Q); d.rectangle([(m + 3) * Q, (m + head - 40) * Q, (m + w - 3) * Q, (m + head) * Q], fill=col + (255,))
    return from_pil(im.resize((im.width // Q, im.height // Q), Image.LANCZOS)), m

@lru_cache(None)
def toastimg(title, tx, col, w=900):
    f1, f2 = font(28 * Q, 'Black'), font(34 * Q, 'Bold'); h = 124; im = Image.new('RGBA', ((w + 24) * Q, (h + 30) * Q)); d = ImageDraw.Draw(im); d.rounded_rectangle([12 * Q, 16 * Q, (12 + w) * Q, (16 + h) * Q], 26 * Q, fill=(0, 0, 0, 120))
    d.rounded_rectangle([12 * Q, 6 * Q, (12 + w) * Q, (6 + h) * Q], 26 * Q, fill=(28, 32, 46, 248), outline=col + (255,), width=4 * Q); d.rounded_rectangle([(12 + 22) * Q, (6 + 24) * Q, (12 + 34) * Q, (6 + h - 24) * Q], 6 * Q, fill=col + (255,))
    d.text(((12 + 56) * Q, (6 + 36) * Q), title, font=f1, fill=col + (255,), anchor='lm'); d.text(((12 + 56) * Q, (6 + 84) * Q), tx, font=f2, fill=(255, 255, 255, 255), anchor='lm')
    return from_pil(im.resize((im.width // Q, im.height // Q), Image.LANCZOS))

class Chat:
    X0, X1, Y0, Y1, HEAD = 430, 1490, 24, 1056, 104
    def __init__(s, S, title, sub='', me='sensei', col=(52, 62, 92), clock='23:40'):
        s.S = S; s.me = me; s.col = col; s.items = []; s.toasts = []; s.heads = [(0.0, title, sub)]; s.clk = [(0.0, clock)]; s.vis = [(0.0, False)]; S.pan = 0
    def show(s): s.vis.append((s.S.t, True))
    def hide(s, wait=.5): s.vis.append((s.S.t, False)); s.S.pause(wait)
    def clock(s, tx): s.clk.append((s.S.t, tx))
    def head(s, title, sub=''): s.heads.append((s.S.t, title, sub))
    def msg(s, who, text, ex='n', ty=.7, gap=.35, se=True, **kw):
        """メッセージを 1 つ出して、送った人の声で読む。ty=「入力中」を出す秒数（自分の発言には出さない）"""
        S = s.S
        if who != s.me and ty: s.items.append(dict(t0=S.t, t1=S.t + ty, kind='typing', who=who)); S.pause(ty)
        s.items.append(dict(t0=S.t, t1=1e9, kind='msg', who=who, text=text, ex=ex, clk=s.clk[-1][1]))
        if se: S.se('pop', .3)
        return S.say(who, text.replace('\n', ''), hide=True, gap=gap, **kw)
    def note(s, who, text, ex='n', dur=1.6, col=None, se='pop'):
        """声のないメッセージ（短い返事・記号・スタンプがわりの文字など）"""
        s.items.append(dict(t0=s.S.t, t1=1e9, kind='msg', who=who, text=text, ex=ex, clk=s.clk[-1][1], col=col))
        if se: s.S.se(se, .3)
        s.S.pause(dur)
    def pic(s, who, fn, args=(), ex='n', dur=2.4):
        """画像つきのメッセージ。fn(*args) は乗算済み BGRA を返す関数"""
        s.items.append(dict(t0=s.S.t, t1=1e9, kind='pic', who=who, fn=fn, args=tuple(args), ex=ex, clk=s.clk[-1][1])); s.S.se('pop', .3); s.S.pause(dur)
    def sys(s, text, dur=1.3, bg=(214, 220, 232), fg=(84, 94, 116)): s.items.append(dict(t0=s.S.t, t1=1e9, kind='sys', text=text, bg=bg, fg=fg)); s.S.pause(dur)
    def toast(s, title, text, dur=3.6, col=(232, 70, 84), se='UI_Chime_01', wait=None, vol=.7):
        """画面の上から出る通知"""
        s.toasts.append(dict(t0=s.S.t, dur=dur, title=title, text=text, col=col))
        if se: s.S.se(se, vol)
        s.S.pause(dur * .62 if wait is None else wait)
    # ---- 描く ----
    def _img(s, it):
        k = it['kind']
        if k == 'sys': return pill(it['text'], 26, it['bg'], it['fg'])
        if k == 'typing': return bubble('・・・', False, 34)
        if k == 'pic': return it['fn'](*it['args'])
        return bubble(it['text'], it['who'] == s.me, 38, 660, it.get('col'))
    def _lay(s, vis):
        """見えている項目の (項目, 上端からの y, 高さ, 名前を出すか) と全体の高さ"""
        out = []; y = 0; prev = None
        for it in vis:
            im = s._img(it); who = it.get('who'); first = who is not None and who != s.me and who != prev; y += (0 if not out else 12 if (who == prev and who is not None) else 26) + (34 if first else 0)
            out.append((it, y, im.shape[0], first)); y += im.shape[0]; prev = who
        return out, y
    def _off(s, vis, ah): return min(0, ah - 20 - s._lay(vis)[1])
    def wrap(s, base):
        S = s.S; X0, X1, Y0, Y1, HEAD = s.X0, s.X1, s.Y0, s.Y1, s.HEAD; pw, ph = X1 - X0, Y1 - Y0; ax0, ay0, aw, ah = X0 + 8, Y0 + HEAD, pw - 16, ph - HEAD - 18
        tcs = sorted({it['t0'] for it in s.items} | {it['t1'] for it in s.items if it['t1'] < 1e8})
        def at(lst, t): return [x for x in lst if x[0] <= t][-1]
        def frame(t):
            im = base(t)
            if S.tend is not None and t >= S.tend: return im
            v = [x for x in s.vis if x[0] <= t][-1]; a = ramp(t, v[0], v[0] + .35) if v[1] else 0.0 if v is s.vis[0] else 1 - ramp(t, v[0], v[0] + .3)      # はじめ（まだ show していない間）は出さない。前は、最初の 0.3 秒だけ枠が見えて、冒頭のサムネイルの絵にかぶっていた
            if a <= .003: return im
            f = im.copy() if a < 1 else im; pn, m = panel(pw, ph, HEAD, s.col); paste(f, pn, X0 - m, Y0 - m)
            area = np.empty((ah, aw, 3), np.uint8); area[:] = (247, 240, 236)
            vis = [it for it in s.items if it['t0'] <= t < it['t1']]; tc = max([x for x in tcs if x <= t], default=0.0); prev = [it for it in s.items if it['t0'] < tc and it['t1'] > tc - 1e-6 and it['t0'] <= tc - 1e-6] if tc else []
            off = lerp(s._off(prev, ah), s._off(vis, ah), eout((t - tc) / .25)); lay, _ = s._lay(vis)
            for it, y, h, first in lay:
                yy = 14 + off + y
                if yy + h < -60 or yy > ah + 60: continue
                b = s._img(it); d = t - it['t0']; al = ramp(d, 0, .14); up = 14 * (1 - eout(d / .2)); k = it['kind']
                if k == 'sys': paste(area, b, aw / 2, yy + up, al, 'mt'); continue
                mine = it['who'] == s.me
                if mine:
                    paste(area, b, aw - 30, yy + up, al, 'rt')
                    if k != 'typing': paste(area, small(it['clk'], 22), aw - 30 - b.shape[1] - 6, yy + up + h - 10, al, 'rb')
                else:
                    if first: paste(area, avatar(it['who'], it.get('ex', 'n')), 26, yy - 34 + up, al); paste(area, small(CAST[it['who']]['name'], 25, (92, 102, 124)), 134, yy - 36 + up, al)
                    paste(area, b, 130, yy + up, al)
                    if k != 'typing': paste(area, small(it['clk'], 22), 130 + b.shape[1] + 6, yy + up + h - 10, al, 'lb')
            f[ay0:ay0 + ah, ax0:ax0 + aw] = area
            _, ti, su = at(s.heads, t); paste(f, small(ti, 40, (255, 255, 255), 'Black'), X0 + 44, Y0 + HEAD / 2 - (14 if su else 0), 1, 'lm')
            if su: paste(f, small(su, 24, (190, 200, 224)), X0 + 46, Y0 + HEAD / 2 + 28, 1, 'lm')
            paste(f, small(at(s.clk, t)[1], 34, (255, 255, 255), 'Black'), X1 - 40, Y0 + HEAD / 2, 1, 'rm')
            for o in s.toasts:
                d = t - o['t0']
                if 0 <= d < o['dur']: ti_ = toastimg(o['title'], o['text'], o['col'], pw - 100); paste(f, ti_, (X0 + X1) / 2, lerp(Y0 - 160, Y0 + 6, eout(d / .28)) - 150 * ein(ramp(d, o['dur'] - .3, o['dur'])), 1 - ramp(d, o['dur'] - .25, o['dur']), 'mt')
            return f if a >= 1 else cv2.addWeighted(f, a, im, 1 - a, 0)
        return frame
