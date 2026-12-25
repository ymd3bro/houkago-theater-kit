# ゲームの素材（抽出ツール「ブルアカ素材抽出」 https://github.com/ymd3bro/blue-archive-asset-extractor が作るフォルダー）を、決まった場所からさがす。
#   場所を「作る.bat assets <フォルダー>」で教えてあれば、そちらが先に使われる（compat.py）。ここは、教えていないときの さがし先。
#   アプリ版（放課後シアター スタジオ）の extract.py の代わりで、抽出ツールを開いたり、ダウンロードを見つけたりは しない。
import os
import paths

def root(scan=False):
    """素材のフォルダー（見つからなければ None）。このキットのフォルダーの中の「素材」「BlueArchive_素材」、となりの「BlueArchive_素材」の順に見る"""
    for d in (os.path.join(paths.TOP, '素材'), os.path.join(paths.TOP, 'BlueArchive_素材'), os.path.join(os.path.dirname(paths.TOP), 'BlueArchive_素材')):
        if any(os.path.isdir(os.path.join(d, s)) for s in ('背景', '音楽', '立ち絵', '効果音')): return d
    return None
