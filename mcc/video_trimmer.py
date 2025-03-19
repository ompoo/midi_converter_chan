def get_duration(video_path: str) -> dict[float, float]:
    import cv2
    import numpy as np

    # 動画を読み込む
    cap = cv2.VideoCapture(video_path)

    # 初期設定
    prev_frame = None
    frame_diffs = []
    threshold = 50000  # 演奏開始/終了の検出閾値
    start_frame, end_frame = None, None

    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))  # 総フレーム数
    fps = cap.get(cv2.CAP_PROP_FPS)  # フレームレート

    for i in range(frame_count):
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        if prev_frame is not None:
            # フレーム間の差分を計算
            diff = cv2.absdiff(prev_frame, gray)
            diff_value = np.sum(diff)

            frame_diffs.append(diff_value)

            # 一定の閾値を超えた最初のフレームを開始点とする
            if start_frame is None and diff_value > threshold:
                start_frame = i

            # 一定の閾値を下回った最後のフレームを終了点とする
            if start_frame is not None and diff_value > threshold:
                end_frame = i

        prev_frame = gray.copy()

    cap.release()

    # 開始・終了フレームを取得
    start_time = start_frame / fps if start_frame else 0
    end_time = end_frame / fps if end_frame else frame_count / fps

    return {"start_time": start_time, "end_time": end_time}


def trim_video(
    input_path: str, output_path: str, start_time: float, end_time: float
) -> None:
    import moviepy.editor as mp

    # 動画をトリミング
    video = mp.VideoFileClip(input_path)
    trimmed_video = video.subclip(start_time, end_time)
    trimmed_video.write_videofile(output_path, codec="libx264")


if __name__ == "__main__":
    video_path = "./sample/movie_sample.mp4"
    duration = get_duration(video_path)
    print(duration)
    trim_video(video_path, "trimmed.mp4", duration["start_time"], duration["end_time"])
