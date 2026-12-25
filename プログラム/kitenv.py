# このキットの「つなぎ」。
#   動画エンジン（engine\ の core.py / kit.py / cast.py …）は、作者が動画づくりに使っているものを、そのまま入れてある。
#   ここでは、エンジンを読み込む前とあとに、ほかの PC でも動くように手を入れる（エンジンのファイルは書きかえない）。
#   ・置き場所: できた動画・台本・設定・自分の素材・キャッシュを、このキットのフォルダーの中にする（paths.py）
#   ・足りない部品の代わり（compat.py）: ゲームの背景がなければ色の背景、曲がなければ無音、立ち絵がなければ「声だけの人」、字体がなければ Windows の字体
#   ・声のソフトが動いていなければ、そのセリフは「声なし」（字幕だけを、読むのにちょうどよい秒数だけ出す）
#   run.py のいちばん上で setup() を呼ぶ（書き出しのときに増える子プロセスでも、同じように呼ばれる）。
import os, sys, json, glob

HERE = os.path.dirname(os.path.abspath(__file__)); ENGINE = os.path.join(HERE, 'engine')
import paths
THUMBS = os.path.join(paths.TOP, 'サムネイル')                            # 冒頭に出すサムネイルの絵（run.py の thumb が作る）
NOPIC = {}                                                               # 舞台に出そうとしたが、立ち絵がなかったキャラ（名前 -> 表示名）
class Stop(Exception): pass                                              # 台本の書きまちがいなど、説明を出して止めるとき

# ---------- 声を入れるか（親プロセスが調べて決め、環境変数 BA_KIT_VOICE で子プロセスに同じ答えを渡す） ----------
VST = dict(off=False, dead=set(), nospk=set(), spk={}, child=False, told=set())
def _load():
    try: d = json.loads(os.environ.get('BA_KIT_VOICE') or '{}')
    except Exception: d = {}
    VST['off'] = bool(d.get('off')); VST['dead'] = set(d.get('dead') or []); VST['nospk'] = {tuple(x) for x in d.get('nospk') or []}
def _save(): os.environ['BA_KIT_VOICE'] = json.dumps(dict(off=VST['off'], dead=sorted(VST['dead']), nospk=sorted(VST['nospk'])))
def novoice():
    """声をまったく入れずに作る（--novoice）"""
    VST['off'] = True; _save()
def tell(key, msg):
    """同じお知らせは 1 回だけ出す（子プロセスでは出さない）"""
    if key not in VST['told'] and not VST['child']: VST['told'].add(key); print(msg, flush=True)
def voiceless(eng, name):
    """この声のセリフを「声なし」にするか。声のソフトが動いていない・その声がソフトに入っていない、のどちらかなら True"""
    import voices
    if VST['off'] or eng in VST['dead'] or (eng, name) in VST['nospk']: return True
    if VST['child']: return False
    lab = (voices.ENG.get(eng) or {}).get('label', eng)
    if eng not in VST['spk']:
        try: VST['spk'][eng] = {s['name'] for s in voices.vv_speakers(eng)} if voices.ENG[eng]['kind'] == 'vv' and voices.up(eng) else None
        except Exception: VST['spk'][eng] = None
        if VST['spk'][eng] is None:
            VST['dead'].add(eng); _save()
            tell('eng:' + eng, f'【声】{lab} が動いていないので、その声のセリフは「声なし」で作ります（{lab} を起動してから作り直すと、声が入ります）' if voices.ENG[eng]['kind'] == 'vv'
                 else f'【声】{lab} は、このキットからは使えません。そのセリフは「声なし」で作ります（アプリ版「放課後シアター スタジオ」なら使えます）')
            return True
    if name not in VST['spk'][eng]:
        VST['nospk'].add((eng, name)); _save(); tell(f'spk:{eng}:{name}', f'【声】この PC の {lab} には「{name}」の声が入っていないので、そのセリフは「声なし」で作ります（{lab} を新しい版にすると入ることがあります）'); return True
    return False

# ---------- 準備 ----------
_done = False
def setup(child=False):
    global _done
    if _done: return
    _done = True
    VST['child'] = child; _load()
    os.environ['BA_CACHE'] = paths.CACHE; os.makedirs(paths.CACHE, exist_ok=True)          # エンジンの作業用フォルダー（声・途中の映像）。core を読む前に決める
    sys.path[:0] = [p for p in (ENGINE, HERE, paths.SCRIPTS) if p not in sys.path]
    import numpy as np, cv2
    import core, kit, cast, compat, voices
    compat.install()                                                       # 足りない部品の代わりを入れる

    # 書き出し先は「できた動画」
    def outdir(mod=None): os.makedirs(paths.OUT, exist_ok=True); return paths.OUT
    core.outdir = outdir

    # 冒頭に出すサムネイルの絵は「サムネイル\<番号>.jpg」（横型は「サムネイル\動画用\<番号>.jpg」）。なければ、筆文字の題字
    def _thumb(s):
        if not hasattr(s, '_th'):
            s._th = None
            if s.thumb and not os.environ.get('BA_NOTHUMB'):
                p = next((q for q in (os.path.join(THUMBS, '動画用', s.no + '.jpg'), os.path.join(THUMBS, s.no + '.jpg')) if os.path.exists(q)), None)
                im = cv2.imdecode(np.fromfile(p, np.uint8), 1) if p else None
                if im is not None and (im.shape[1] > im.shape[0]) == kit.WIDE: s._th = np.ascontiguousarray(cv2.resize(im, (core.W, core.H), interpolation=cv2.INTER_CUBIC) if im.shape[:2] != (core.H, core.W) else im)
        return s._th
    kit.Short._thumb = _thumb

    # おわりの札のクレジットは、じっさいに使えた声のソフトと曲に合わせて作る（台本で S.fan = False とすると「ブルーアーカイブ 非公式ファン動画」を出さない。S.vcredit = '…' で声の表記を足せる）
    def credits(s):
        keep = s.bgms; s.bgms = [b for b in keep if compat.bgm_path(b)]
        try: return compat.credits(s, dict(fan=getattr(s, 'fan', True), vcredit=getattr(s, 'vcredit', '')))
        finally: s.bgms = keep
    kit.Short.credits = credits

    # 立ち絵: 使うキャラのぶんだけ、エンジンが読む場所に並べる。絵がないキャラは「声だけの人」
    pic = {}
    def haspic(who):
        d = (cast.CAST.get(who) or {}).get('dir')
        if (who, d) not in pic: pic[(who, d)] = bool(d) and compat.has_sprite(d)
        return pic[(who, d)]
    def known(who):
        c = cast.CAST.get(who)
        if c is None: raise Stop(f'台帳（engine\\cast.py）にも台本にもないキャラです: {who}（名前の一覧は「作る.bat list chars」）')
        return c
    use0 = kit.use
    def use(who):
        c = known(who); c.setdefault('name', who); c.setdefault('voice', ('四国めたん', 'ノーマル', 1.1, 0.0, 1.1))     # 台本の中で足したキャラは、名前と声を書かなくても動く
        if c.get('dir') and not haspic(who): c.pop('dir'); c['nopic'] = True
        if c.get('dir'): compat.ready_char(who)
        elif not c.get('doodle'):
            c['off'] = True                                                                                     # 絵がないキャラは「声だけの人」
            if 'dir' in core.CH.get(who, {}): core.CH.pop(who)                                                  # エンジンに書いてある顔の位置は、絵がなければ使わない
        return use0(who)
    kit.use = use
    sprite0 = core.sprite
    def sprite(dst, who, *a, **k):
        if haspic(who): return sprite0(dst, who, *a, **k)
    for m in (core, kit):
        if getattr(m, 'sprite', None) is sprite0: m.sprite = sprite
    on0 = kit.Short.on
    def on(s, *whos, **over):
        keep = []
        for w in whos:
            c = known(w)
            if c.get('doodle') or haspic(w): keep.append(w)
            else: NOPIC[w] = c['name']
        return on0(s, *keep, **{k: v for k, v in over.items() if k in keep or k == 'apart'})
    kit.Short.on = on

    # 声のソフトが動いていない・その声が入っていないセリフは、声なしにする（もう作ってある声は、そのまま使う）
    say0 = core.TL.say
    def say(s, who, txt, gap=.3, at=None, wait=True, **kw):
        if not kw.get('mute') and not kw.get('vfile'):
            L = dict(who=who, text=txt, **kw); nm, _, speed, *_ = s.vparam(L); eng, name = voices.split(nm)
            if VST['off'] or (not os.path.exists(s.vpath(L)) and voiceless(eng, name)): kw.update(mute=True, quiet=True, dur=compat.est(kw.get('read') or txt, speed))
        return say0(s, who, txt, gap=gap, at=at, wait=wait, **kw)
    core.TL.say = say

def video(mod, name):
    """映像を書き出す（エンジンの core.video と同じ作り。同時に動かす数だけ、PC のコアの数に合わせる）"""
    import core
    from concurrent.futures import ProcessPoolExecutor, as_completed
    for p in glob.glob(os.path.join(glob.escape(core.CACHE), f'{mod.KEY}_seg*.mp4')): os.remove(p)
    n = int(round(mod.tl.end * core.FPS)); step = 90; jobs = [(name, k, a, min(n, a + step)) for k, a in enumerate(range(0, n, step))]
    nw = max(1, min(10, (os.cpu_count() or 4) - 1, len(jobs))); shown = -1
    with ProcessPoolExecutor(nw) as ex:
        fs = [ex.submit(core.chunk, j) for j in jobs]
        for d, x in enumerate(as_completed(fs), 1):
            x.result(); pc = d * 10 // len(jobs)
            if pc != shown: shown = pc; print(f'  映像 {pc * 10}%', flush=True)
    with open(os.path.join(core.CACHE, mod.KEY + '_list.txt'), 'w') as g: g.writelines(f"file '{mod.KEY}_seg{j[1]:03d}.mp4'\n" for j in jobs)
    print('映像', n, 'コマ')
