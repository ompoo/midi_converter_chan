import requests
import re

def get_youtube_thumbnail(video_url: str) -> None:
    # 正規表現を使って動画IDを抽出
    match = re.search(r"v=([a-zA-Z0-9_-]+)", video_url)
    
    if not match:
        print("動画IDの抽出に失敗しました。URLが正しいか確認してください。")
        return
    
    video_id = match.group(1)
    
    # サムネイルURLを生成
    thumbnail_url = f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
    
    # サムネイル画像をダウンロード
    response = requests.get(thumbnail_url)
    
    # 画像が取得できたか確認
    if response.status_code == 200:
        with open(f"{video_id}_thumbnail.jpg", "wb") as file:
            file.write(response.content)
        print(f"サムネイル画像を保存しました: {video_id}_thumbnail.jpg")
    else:
        print("サムネイル画像の取得に失敗しました。")

# 使用例
# video_url = "https://www.youtube.com/watch?v=2R_LwO3Zi7s&ab_channel=RIN__"
# get_youtube_thumbnail(video_url)
