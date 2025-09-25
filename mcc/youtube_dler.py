
import yt_dlp

def youtube_dler(url: str, save_path: str) -> None:
    ydl_opts = {
        'outtmpl': save_path + '/video.%(ext)s',  # 保存先とファイル名のテンプレート
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',  # mp4形式を優先
        'merge_output_format': 'mp4'  # 結合時の出力形式をmp4に指定
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


if __name__ == "__main__":
    # テスト用のコード
    print("yt-dlp version:", yt_dlp.version.__version__)
    # youtube_dler('https://www.youtube.com/watch?v=sQs6RLLj8TU',  r'c:/Users/gkdm2/MCC/Hackathon2025Spring-D/mcc')
