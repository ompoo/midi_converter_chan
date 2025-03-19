import requests

def get_youtube_thumbnail(video_url :str) -> None:
    # 動画URLからIDを抽出
    video_id = video_url.split("v=")[-1]
    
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
# video_url = "https://www.youtube.com/watch?v=a_0L2f6umq0"
# get_youtube_thumbnail(video_url)
