import cv2

class VideoHolder:
    cap: cv2.VideoCapture

    def __init__(self, video_path: str):
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        if not self.cap.isOpened():
            print("動画ファイルが開けませんでした。パスを確認してください。")

    def get_frame(self) -> cv2.typing.MatLike:
        if self.cap is None:
            print("動画ファイルが開かれていません。")
            return None
        else:
            # 最初のフレームを取得
            ret, frame = self.cap.read()
            if ret:
                return frame
            
    def restart(self):
        if self.cap is not None:
            self.cap.release()
        self.cap = cv2.VideoCapture(self.video_path)
        if not self.cap.isOpened():
            print("動画ファイルが開けませんでした。パスを確認してください。")

    def close(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def __del__(self):
        self.close()
        