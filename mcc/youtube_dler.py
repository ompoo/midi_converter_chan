from __future__ import unicode_literals  # ファイルの最初に移動
import youtube_dl

def youtube_dler(url :str, save_path :str) -> None:
    ydl_opts = {
        'outtmpl': save_path + '/%(title)s.%(ext)s',  # 保存先とファイル名のテンプレート
    }
    with youtube_dl.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


# youtube_dler('https://www.youtube.com/watch?v=sQs6RLLj8TU',  r'c:/Users/gkdm2/MCC/Hackathon2025Spring-D/mcc')
