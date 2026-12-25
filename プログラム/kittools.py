# このキットの道具: 部品の点検（doctor）・素材の場所の設定（assets）・名前の一覧（list）・足りない素材のまとめ・サムネイル（thumb）・読み違えの点検（lint）
import os, sys, re, json
import paths

VOICEVOX_URL = 'https://voicevox.hiroshiba.jp/'; AIVIS_URL = 'https://aivis-project.com/'
EXTRACTOR_URL = 'https://github.com/ymd3bro/blue-archive-asset-extractor'

# ---------- 部品の点検 ----------
def doctor():
    print('== 部品の点検 ==')
    v = sys.version_info; print(f"[{'OK' if v >= (3, 10) else '古い'}] Python {v.major}.{v.minor}.{v.micro}" + ('' if v >= (3, 10) else '  → 3.10 より新しい Python を入れてください（3.12 で確かめてあります）'))
    vers = []; miss = []
    for imp, pip in (('numpy', 'numpy'), ('cv2', 'opencv-python-headless'), ('PIL', 'pillow'), ('imageio_ffmpeg', 'imageio-ffmpeg')):
        try: m = __import__(imp); vers.append(f"{pip} {getattr(m, '__version__', '')}".strip())
        except Exception: miss.append(pip)
    if miss:
        print('[ない] Python の部品:', '、'.join(miss)); print('       → 「はじめに.bat」を実行してください（部品を、このフォルダーの env に入れます）'); return 1
    print('[OK] Python の部品:', ' / '.join(vers))
    try:
        import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe(); print('[OK] ffmpeg（imageio-ffmpeg に入っているもの）' if os.path.isfile(ff) else '[ない] ffmpeg')
    except Exception as e: print('[ない] ffmpeg:', str(e)[:100], '\n       → 「はじめに.bat」をもう一度実行してください'); return 1
    import kitenv; kitenv.setup()
    import core, cast, compat, voices
    # 字体
    for face, lab in (('sans', 'Noto Sans JP（字幕・札の字）'), ('serif', 'Noto Serif JP（太い明朝）')):
        p = core.FONTS.get(face)
        if p and os.path.isfile(p): print(f'[OK] 字体: {lab}')
        else:
            q = compat.font_file(face); print(f'[代用] 字体: {lab} がないので、{os.path.basename(q) if q else "Pillow の字体（日本語は出ません）"} を使います' + ('' if q else '  → Windows の「日本語の補助フォント」か Noto Sans JP を入れてください'))
    # 声
    used = {}
    for k, c in cast.CAST.items():
        eng, nm = voices.split(c['voice'][0]); used.setdefault(eng, set()).add(nm)
    for eng, url, must in (('voicevox', VOICEVOX_URL, True), ('aivis', AIVIS_URL, False)):
        lab = voices.ENG[eng]['label']
        if voices.up(eng):
            try: sp = {s['name'] for s in voices.vv_speakers(eng)}
            except Exception: sp = set()
            print(f'[OK] 声: {lab} が動いています（声 {len(sp)} 人）'); no = sorted(used.get(eng, set()) - sp)
            if no: print(f'       台帳（engine\\cast.py）が使う声のうち、この {lab} に入っていないもの: ' + '、'.join(no) + '\n       → その声のキャラのセリフは「声なし」になります（新しい版にすると入ることがあります）')
        elif voices.exe(eng): print(f'[--] 声: {lab} は入っていますが、動いていません  → {lab} を起動して、開いたままにしてください')
        elif must: print(f'[--] 声: {lab} が見つかりません（なくても「声なし」で作れます）  → 入手: {url} 。入れたら起動して、開いたままにしてください')
        else: print(f'[--] 声: {lab}（なくてもかまいません。使うときは {url} ）')
    # ゲームの素材
    A = compat.ASSETS; n_bg = len(compat.game_bgs()); n_ch = len(compat.tachie_rows())
    try: n_bgm = sum(1 for f in os.listdir(os.path.join(A, '音楽')) if f.lower().endswith('.ogg'))
    except OSError: n_bgm = 0
    n_se = sum(1 for p in compat.se_index().values() if not os.path.dirname(p).startswith(paths.OWN))
    if n_bg or n_ch or n_bgm:
        print(f'[OK] ゲームの素材: {A}'); print(f'       背景 {n_bg} 枚 / 曲 {n_bgm} 曲 / 立ち絵 {n_ch} 組 / 効果音 {n_se} 個')
        if not n_ch: print('       立ち絵一覧.csv が見つからないので、立ち絵は使えません（抽出ツールで「立ち絵」を取り出すと、できます）')
    else:
        print('[--] ゲームの素材: ありません（なくても、色の背景・声だけの人・無音で作れます）')
        print(f'       → 入手: ブルーアーカイブを入れた PC で、抽出ツール（{EXTRACTOR_URL} ）を使って取り出します。')
        print('          取り出したフォルダー（BlueArchive_素材）の場所を、「作る.bat assets <その場所>」で教えてください。')
    own = {k: len(compat.own(k)) for k in ('bg', 'bgm', 'se')}; oc = len(compat.own_chars())
    if any(own.values()) or oc: print(f"[OK] 自分の素材: 背景 {own['bg']} / 曲 {own['bgm']} / 効果音 {own['se']} / オリジナルキャラ {oc}")
    npic = sum(1 for c in cast.CAST.values() if c.get('dir') or c.get('doodle')); print(f'     台帳のキャラ {len(cast.CAST)} 人のうち、絵が出るのは {npic} 人（ほかは、声だけで出ます）')
    print('見本: 「作る.bat s01」「作る.bat l01」は、いまのままで作れます（素材を使わない見本）。「作る.bat s02」「作る.bat l02」は、ゲームの素材があると絵と曲が入ります。')
    return 0

def assets(arg):
    """ゲームの素材（抽出ツールが作った BlueArchive_素材）の場所を覚える。none で忘れる"""
    c = paths.conf()
    if arg in ('none', 'なし'):
        c.pop('assets', None); paths.conf_save(c); print('ゲームの素材の場所を、未設定に戻しました'); return 0
    d = os.path.abspath(arg.strip('"'))
    if not os.path.isdir(d): print('フォルダーが見つかりません:', d); return 1
    if not any(os.path.isdir(os.path.join(d, s)) for s in ('背景', '音楽', '立ち絵', '効果音')):
        print('このフォルダーには、背景・音楽・立ち絵・効果音 のフォルダーがありません:', d); print('抽出ツールが素材を入れたフォルダー（BlueArchive_素材）をえらんでください'); return 1
    c['assets'] = d; paths.conf_save(c); print('ゲームの素材の場所を覚えました:', d); print('「作る.bat doctor」で、中身の数を確かめられます'); return 0

# ---------- 名前の一覧 ----------
def listing(kind, word=''):
    import kitenv; kitenv.setup()
    import core, cast, compat, voices
    hit = lambda s: word.lower() in s.lower()
    def show(title, names):
        names = [n for n in names if hit(n)]; print(f'-- {title}: {len(names)}')
        for n in names: print(n)
    if kind == 'bg':
        show('キットが描く背景（素材がなくても使える）', [compat.COL + k for k in compat.COLORS]); show('自分の背景（自分の素材\\背景）', sorted(compat.own('bg'))); show('ゲームの背景', compat.game_bgs())
    elif kind == 'bgm':
        try: g = sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(compat.ASSETS, '音楽')) if f.lower().endswith('.ogg'))
        except OSError: g = []
        show('自分の曲（自分の素材\\曲）', sorted(compat.own('bgm'))); show('ゲームの曲（名前の頭だけ書けばよい。例: Theme_04）', g)
    elif kind == 'se':
        idx = compat.se_index(); show('合成音（素材がなくても使える）', sorted(core.SYN)); show('自分の効果音（自分の素材\\効果音）', sorted(k for k in idx if k.startswith(compat.MY))); show('ゲームの効果音', sorted(k for k in idx if not k.startswith(compat.MY)))
    elif kind == 'chars':
        rows = []
        for k, c in cast.CAST.items():
            mark = '絵あり' if c.get('dir') or c.get('doodle') else '声だけ'; v = c['voice']; s = f"{k:16s} {c.get('full') or c['name']}（{c.get('sub') or '所属なし'}） [{mark}] 声={v[0]}（{v[1]}） 表情={' '.join(c.get('ex') or {}) or '-'}"
            if hit(s): rows.append(s)
        print(f'-- キャラ: {len(rows)}（いちばん左が、台本に書く名前）'); print('\n'.join(rows))
    elif kind == 'voices':
        for eng in ('voicevox', 'aivis'):
            lab = voices.ENG[eng]['label']
            if not voices.up(eng): print(f'-- {lab}: 動いていません'); continue
            for s in voices.vv_speakers(eng):
                if hit(s['name']): print(f"{voices.join(eng, s['name'])}: {' / '.join(s['styles'])}")
    else: print('list のあとに書けるもの: bg（背景）/ bgm（曲）/ se（効果音）/ chars（キャラ）/ voices（声）。うしろに言葉を足すと、その言葉を含む名前だけ出します（例: list bg Class）'); return 1
    return 0

# ---------- 足りない素材のまとめ ----------
def report(mod):
    """台本が使った素材のうち、この PC になかったものと、声なしになったセリフの数を出す"""
    import core, compat, kitenv
    S = getattr(mod, 'S', None); tl = mod.tl; idx = compat.se_index(); bg = []; bgm = []; se = []; who = list(kitenv.NOPIC.values())
    if S is not None:
        bg = [c['bg'] for c in S.scenes if not compat.bg_ok(c['bg'])]; bgm = [b for b in S.bgms if not compat.bgm_path(b)]
    for name in [x[1] for x in tl.ses] + [lp['name'] for lp in tl.loops]:
        if isinstance(name, str) and name not in core.SYN and name not in idx: se.append(name)
    u = lambda xs: list(dict.fromkeys(xs)); out = []
    if u(bg): out.append(f"背景 {len(u(bg))}（紺色の背景で代用）: {'、'.join(u(bg)[:6])}")
    if u(bgm): out.append(f"曲 {len(u(bgm))}（無音）: {'、'.join(u(bgm)[:6])}")
    if u(se): out.append(f"効果音 {len(u(se))}（無音）: {'、'.join(u(se)[:8])}")
    if u(who): out.append(f"立ち絵 {len(u(who))} 人（声だけで出る）: {'、'.join(u(who)[:8])}")
    if out: print('【この PC になかった素材】\n  ' + '\n  '.join(out) + '\n  → 「作る.bat doctor」で、入手のしかたが出ます')
    q = sum(1 for L in tl.lines if L.get('quiet')); n = len(tl.lines)
    if q: print(f'【声】{n} 行のうち {q} 行が「声なし」です')
    return out

# ---------- サムネイル ----------
def _at(lst, t):
    v = None
    for a in lst:
        if a[0] <= t: v = a
    return v
def _pick(S, end):
    """登場人物がいちばん多く並んでいるコマをえらぶ（題字・幕の札・暗転・寄りの間は、えらばない）"""
    def busy(t):
        c = _at(S.cams, t)
        return bool(c and c[1]) or any(k in ('chapter', 'title', 'black') and t0 - .3 <= t < t0 + a.get('dur', 0) + .6 for t0, k, a in S.fxs)
    count = lambda t: sum(1 for w, l in S.pos.items() if (_at(l, t) or (0, None))[1] is not None)
    cand = [L['t0'] + min(.7, (L['t1'] - L['t0']) * .4) for L in S.tl.lines if not L.get('mute') or L.get('quiet')] or [end * k / 20 for k in range(2, 18)]; best = None
    for t in cand:
        if t < 4 or t > end - 6 or busy(t): continue
        n = count(t); sc = min(n, 4) + (.4 if 2 <= n <= 3 else 0) - abs(t / end - .35) * .6
        if best is None or sc > best[0]: best = (sc, t)
    return best[1] if best else end * .3
def thumb(mod, at=None):
    """動画の 1 コマを、会話の枠なしで描き直して、題名を太い明朝でのせる -> サムネイル\\<番号>.jpg（横型は 1280x720。冒頭に出す用の 1920x1080 は サムネイル\\動画用）"""
    import numpy as np, cv2, core, kit, compat, kitenv
    from PIL import Image, ImageDraw, ImageFilter
    S = getattr(mod, 'S', None)
    if S is None: print('kit を使っていない台本は、サムネイルを作れません'); return 1
    W, H = core.W, core.H; wide = W > H; t = float(at) if at is not None else _pick(S, mod.tl.end)
    keep = (S.tl.cur, S.narrs, S.tag, S.pan, S.__dict__.get('_th', 0)); places = [c['place'] for c in S.scenes]
    S.tl.cur = lambda t, hold=.7: (None, 0); S.narrs = []; S.tag = None; S.pan = 0; S._th = None
    for c in S.scenes: c['place'] = None
    try: f = mod.frame(t).copy()
    finally:
        S.tl.cur, S.narrs, S.tag, S.pan = keep[:4]
        if keep[4] == 0: S.__dict__.pop('_th', None)
        else: S._th = keep[4]
        for c, pl in zip(S.scenes, places): c['place'] = pl
    lines = list(S.tlines); n = len(lines)
    if wide: y0, y1 = 520, 1080; ys = [905] if n == 1 else [800, 960]; mw, ms = 1760, 168
    else: y0, y1 = 800, 1480; ys = [1330] if n == 1 else [1240, 1420] if n == 2 else [1170, 1330, 1490]; mw, ms = 1000, 150
    g = np.clip((np.arange(H, dtype=np.float32) - y0) / (y1 - y0), 0, 1)[:, None, None] ** .8 * .86
    f = (f * (1 - g) + np.array((44, 18, 10), np.float32) * g).astype(np.uint8)                      # 下を紺色に落として、題名を読みやすくする
    yy = ys[:n] if len(ys) >= n else [ys[0] + i * 150 for i in range(n)]; rows = [(ln, y, int(min(ms * .86, mw * .93 / max(1.0, kit._wd(ln))))) for ln, y in zip(lines, yy)]
    im = Image.fromarray(f[:, :, ::-1].copy()); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); cx = im.width // 2; F = compat.mincho
    for s, y, sz in rows: sd.text((cx + sz // 28, y + sz // 12), s, font=F(sz), fill=(4, 8, 24, 200), anchor='mm', stroke_width=sz // 7, stroke_fill=(4, 8, 24, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); im.paste(sh, (0, 0), sh); d = ImageDraw.Draw(im); ac = tuple(min(255, int(c * .75 + 255 * .25)) for c in S.accent)
    for s, y, sz in rows: d.text((cx, y), s, font=F(sz), fill=ac, anchor='mm', stroke_width=sz // 7, stroke_fill=ac)                      # 外ぶち（その回の色）
    for s, y, sz in rows: d.text((cx, y), s, font=F(sz), fill=(12, 18, 44), anchor='mm', stroke_width=sz // 11, stroke_fill=(12, 18, 44))    # こい紺のふち
    for s, y, sz in rows: d.text((cx, y), s, font=F(sz), fill=(255, 255, 255), anchor='mm')
    f = np.ascontiguousarray(np.array(im)[:, :, ::-1]); T = kitenv.THUMBS; os.makedirs(T, exist_ok=True); p = os.path.join(T, f'{S.no}.jpg')
    if wide:
        os.makedirs(os.path.join(T, '動画用'), exist_ok=True); cv2.imencode('.jpg', f, [cv2.IMWRITE_JPEG_QUALITY, 93])[1].tofile(os.path.join(T, '動画用', f'{S.no}.jpg'))
        f = cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imencode('.jpg', f, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(p)
    print(f'サムネイル: {p}（{t:.1f} 秒のコマ）'); print('動画の冒頭にこの絵を出すには、もう一度「作る.bat <名前> all」で書き出してください'); return 0

# ---------- 読み違えの点検（VOICEVOX に読みを聞くだけ。声は作らない） ----------
RULES = [                                                                    # (セリフに含まれる形, 読みに出てはいけない形 / 出ているべき形, 説明)
    (r'辛', ('bad', 'ツラ'), '「辛」が つら'), (r'うへ', ('bad', 'ウエ'), '「うへ」が うえ'), (r'(?<![0-9０-９十百千])[2２二]人', ('need', 'フタリ'), '「2人」が ふたり でない'),
    (r'(?<![0-9０-９])[1１一]人', ('need', 'ヒトリ'), '「1人」が ひとり でない'), (r'(^|[、。！？…\s])は[、っぁあー]', ('bad', "ワ'"), '文頭の「は」が わ'),
    (r'(ふ|わ|あ|に|く|が|な)?は(っ)?は', ('bad', 'ワ'), '笑い声の「は」が わ（目で確かめる）'), (r'[上下]手', ('show', ''), '上手/下手の読み'), (r'今日', ('bad', 'コンニチ'), '「今日」が こんにち'),
    (r'明日', ('show', ''), '明日（あした/あす）'), (r'一日', ('show', ''), '一日（いちにち/ついたち）'), (r'[0-9０-９]+辛', ('show', ''), '◯辛'),
    (r'[0-9０-９]+[個本匹枚杯件人回分秒点円台冊]', ('skip', ''), ''), (r'[A-Za-zＡ-Ｚａ-ｚ]{2,}', ('show', ''), '英字'),
]
def lint(mod, name, show_all=False):
    import voices
    if not voices.up('voicevox'): print('VOICEVOX が動いていないので、読みを確かめられません（VOICEVOX を起動してから、もう一度）'); return 1
    url = voices.ENG['voicevox']['url']; sp = {}; tl = mod.tl; n = 0
    for s in json.loads(voices.vv(url, '/speakers', timeout=30)):
        for st in s['styles']: sp[(s['name'], st['name'])] = st['id']
    for L in tl.lines:
        if L.get('mute'): continue
        tx = L['text'].replace('\n', ''); hit = [r for r in RULES if r[1][0] != 'skip' and re.search(r[0], tx)]; nm, style, *_ = tl.vparam(L)
        if not hit or (nm, style) not in sp: continue
        kana = json.loads(voices.vv(url, '/audio_query', 'POST', text=tl.reading(L), speaker=sp[(nm, style)])).get('kana', ''); flat = re.sub(r'[_/]', '', kana); bare = flat.replace("'", '')
        for pat, (mode, key), why in hit:
            if (mode == 'bad' and (key in flat or key in bare)) or (mode == 'need' and key not in bare) or (mode == 'show' and show_all):
                print(f'{name} [{why}] {tx[:34]} → {kana[:90]}'); n += 1; break
    print(f'-- {name}: あやしい行 {n}。直すときは S.words((\'漢字\', \'よみ\')) か、その行に read=\'よみ\' を付けます'); return 0
