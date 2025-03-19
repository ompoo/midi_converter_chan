import cv2

def get_first_frame(video_path :str) -> None:
    # 動画を開く
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("動画ファイルが開けませんでした。パスを確認してください。")
    else:
        # 最初のフレームを取得
        ret, frame = cap.read()

        if ret:
            # 最初のフレームを画像として保存
            cv2.imwrite('first_frame.jpg', frame)
            print("最初のフレームを画像として保存しました。")
        else:
            print("フレームの取得に失敗しました。")

        # 動画のリソースを解放
        cap.release()

# get_first_frame('sample.mp4')