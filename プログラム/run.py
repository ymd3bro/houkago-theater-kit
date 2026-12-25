# 動画を作る入り口。ふつうは、いちばん上のフォルダーの「作る.bat」から呼ぶ。
#   作る.bat <台本の名前>                 … 台本\<名前>.py から動画を作る（声 → 映像 → 音 → mp4 → 確認用の一覧画像）。名前が l＋数字で始まると横型、ほかは縦型
#   作る.bat <名前> still 3 10.5 20      … その秒のコマだけを描いて、1 枚の一覧画像にする（書き出す前の確かめ用。--big で大きく）
#   作る.bat <名前> info                 … セリフと時間の一覧
#   作る.bat <名前> thumb [秒]           … サムネイルを作る（作ったあと「all」で書き出し直すと、動画の冒頭にその絵が出る）
#   作る.bat <名前> all                  … 声は作り直さず、映像 → 音 → mp4 だけ
#   作る.bat <名前> lint                 … 読み違えやすいセリフを VOICEVOX に聞いて洗い出す（--all で、目で確かめたい行も）
#   作る.bat <名前> script               … セリフを書き出した文書（できた動画\<名前>.md）
#   作る.bat doctor                      … 部品の点検（足りない物と、その入手のしかたを出す）
#   作る.bat assets <フォルダー>         … ゲームの素材（抽出ツールが作った BlueArchive_素材）の場所を覚える
#   作る.bat list bg|bgm|se|chars|voices [言葉]   … 台本に書ける名前の一覧
#   どの命令にも --novoice を付けると、声を入れずに作る。
import sys, os, re, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]; OPTS = {a for a in sys.argv[1:] if a.startswith('--')}
NOMOD = ('doctor', 'assets', 'list', 'help')
NAME = os.path.splitext(os.path.basename(ARGS[0]))[0] if ARGS and ARGS[0] not in NOMOD else None       # 「台本\s01.py」と書いてもよい
if NAME:                                                                 # ここは、書き出しのときに増える子プロセスでも実行される（エンジンを読む前の準備）
    if re.match(r'l\d', NAME): os.environ['BA_WIDE'] = '1'               # l01 など: 横型（1920x1080）
    try:
        import kitenv; kitenv.setup(child=__name__ != '__main__')
    except ImportError as e:
        if __name__ == '__main__': print('Python の部品が足りません:', e, '\n「はじめに.bat」を実行してから、もう一度ためしてください。'); sys.exit(1)
        raise

def load(name):
    try: mod = importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name: raise
        import paths; print(f'台本が見つかりません: {os.path.join(paths.SCRIPTS, name + ".py")}'); sys.exit(1)
    if not all(hasattr(mod, k) for k in ('KEY', 'OUT', 'tl', 'frame')): print(f'{name}.py の最後に「KEY, OUT, tl, frame = S.export()」がありません'); sys.exit(1)
    return mod

def main():
    if not ARGS or ARGS[0] == 'help': print(''.join(l[1:] for l in open(os.path.abspath(__file__), encoding='utf-8').readlines()[1:12])); return 0
    import kittools
    if ARGS[0] == 'doctor': return kittools.doctor()
    if ARGS[0] == 'assets':
        if len(ARGS) < 2: print('使い方: 作る.bat assets <BlueArchive_素材 の場所>   （未設定に戻すときは assets none）'); return 1
        return kittools.assets(ARGS[1])
    if ARGS[0] == 'list': return kittools.listing(ARGS[1] if len(ARGS) > 1 else '', ARGS[2] if len(ARGS) > 2 else '')
    import core, kit, paths
    cmd = ARGS[1] if len(ARGS) > 1 else 'make'; rest = ARGS[2:]
    if '--novoice' in OPTS: kitenv.novoice()
    mod = load(NAME); t0 = time.time()
    if cmd == 'make':
        core.synth(mod); mod = importlib.reload(mod)                     # 声の長さが決まってから、組み直す
        kittools.report(mod); print(f'{NAME}: セリフ {len(mod.tl.lines)} 行 / {mod.tl.end:.1f} 秒 / {core.W}x{core.H}', flush=True)
        kitenv.video(mod, NAME); core.audio(mod); core.mux(mod); kit.check(mod)
        print(f'できました（{time.time() - t0:.0f} 秒）: {os.path.join(core.outdir(mod), mod.OUT)}')
    elif cmd == 'info': core.info(mod); kittools.report(mod)
    elif cmd == 'synth': core.synth(mod)
    elif cmd == 'still':
        if not rest: print('使い方: 作る.bat <名前> still <秒> <秒> ...'); return 1
        big = '--big' in OPTS; core.still(mod, rest, cols=min(len(rest), 4 if big else 8), scale=.45 if big else .25)
    elif cmd == 'video': kitenv.video(mod, NAME)
    elif cmd == 'audio': core.audio(mod)
    elif cmd == 'mux': core.mux(mod)
    elif cmd == 'all': kitenv.video(mod, NAME); core.audio(mod); core.mux(mod); print(f'できました（{time.time() - t0:.0f} 秒）: {os.path.join(core.outdir(mod), mod.OUT)}')
    elif cmd == 'check': kit.check(mod)
    elif cmd == 'thumb': return kittools.thumb(mod, rest[0] if rest else None)
    elif cmd == 'lint': return kittools.lint(mod, NAME, '--all' in OPTS)
    elif cmd == 'script':
        if not hasattr(mod, 'S'): print('kit を使っていない台本は、書き出せません'); return 1
        p = os.path.join(core.outdir(mod), os.path.splitext(mod.OUT)[0] + '.md'); open(p, 'w', encoding='utf-8').write(mod.S.script_md()); print(p)
    else: print('知らない命令です:', cmd, '（「作る.bat help」で一覧）'); return 1
    return 0

if __name__ == '__main__':
    try: sys.exit(main() or 0)
    except Exception as e:
        if type(e).__name__ != 'Stop': raise
        print('台本を読めませんでした:', e); sys.exit(1)
