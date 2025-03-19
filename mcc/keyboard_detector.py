import cv2
import numpy as np


def detect_keyboard(image: cv2.typing.MatLike, debug: bool = False) -> dict:
    if debug:
        # 検出結果を描画
        output_image = image.copy()

    # グレースケール化
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # エッジ検出（Cannyフィルタ）
    edges = cv2.Canny(gray, 50, 150)

    # Hough変換で線を検出
    lines = cv2.HoughLinesP(
        edges, 1, np.pi / 180, threshold=100, minLineLength=50, maxLineGap=10
    )

    # 水平線のy座標を収集
    y_coords = []
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if abs(y1 - y2) < 5 and abs(x1 - x2) > image.shape[0] / 2:  # 水平ラインのみ抽出
                y_coords.append((y1 + y2) / 2)
                cv2.line(output_image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 2)

    y_coords.sort()
    if image.shape[0] - y_coords[-1] > 10:
        y_coords.append(image.shape[0] - 1)
    y_ranges = {(y_coords[i], y_coords[i + 1]): 0 for i in range(len(y_coords) - 1)}

    # 垂直線のx座標を収集
    x_coords = []
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if abs(x1 - x2) < 5:  # 垂直ラインのみ抽出
                x_coords.append((y1, y2))
                cv2.line(output_image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 2)

    for x1, x2 in x_coords:
        for y_range in y_ranges.keys():
            if x1 < y_range[1] and y_range[0] < x2:
                y_ranges[y_range] += 1

    # y座標をクラスタリングして、最も多いラインを鍵盤とみなす
    if len(y_ranges) > 0:
        # 最も多いラインを取得
        keyboard_range = max(y_ranges, key=y_ranges.get)
        # 鍵盤部分を切り抜く
        keyboard_region = image[int(keyboard_range[0]) : int(keyboard_range[1]), :]
    else:
        keyboard_region = image  # 失敗時は全体を返す

    # 鍵盤の範囲（上端, 下端）が事前に特定されている
    keyboard_top, keyboard_bottom = keyboard_range
    keyboard_height = keyboard_bottom - keyboard_top

    # 鍵盤部分を切り抜く
    keyboard_region = image[int(keyboard_top) : int(keyboard_bottom), :]

    if debug:
        cv2.imshow("Detected Keyboard Region", keyboard_region)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        cv2.imshow("Detected Keys", output_image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        cv2.imwrite("detected_keyboard.jpg", output_image)

    # グレースケール変換
    keyboard_gray = cv2.cvtColor(keyboard_region, cv2.COLOR_BGR2GRAY)

    # 二値化（黒鍵を強調）
    _, thresh = cv2.threshold(keyboard_gray, 80, 255, cv2.THRESH_BINARY_INV)
    if debug:
        cv2.imshow("Thresholded Image", thresh)

    scan_y = keyboard_height // 4
    scan_line = thresh[int(scan_y), :]

    # 明暗の変化を検出して黒鍵の位置を特定
    black_keys = []
    prev_pixel = 0
    min_black_key_width = 10  # ノイズ除去用（小さすぎる変化を無視）

    for x in range(1, len(scan_line)):
        if scan_line[x] == 255 and prev_pixel == 0:  # 白 → 黒（黒鍵の開始）
            start_x = x
        elif scan_line[x] == 0 and prev_pixel == 255:  # 黒 → 白（黒鍵の終了）
            if x - start_x > min_black_key_width:  # ノイズ除去
                black_keys.append((start_x, x))  # 黒鍵の範囲を保存
        prev_pixel = scan_line[x]


    # 黒鍵の位置を元に白鍵の位置を推定
    white_keys = []
    for i in range(len(black_keys) - 1):
        white_keys.append((black_keys[i][1], black_keys[i + 1][0]))

    if black_keys[0][0] > 10:
        white_keys.insert(0, (0, black_keys[0][0]))
    if black_keys[-1][1] < len(scan_line) - 10:
        white_keys.append((black_keys[-1][1], len(scan_line) - 1))

    if debug:
        print("Black Keys:", black_keys)
        print("White Keys:", white_keys)
        for x1, x2 in black_keys:
            cv2.line(
                output_image,
                (int(x1), int(keyboard_range[0] + scan_y)),
                (int(x2), int(keyboard_range[0] + scan_y)),
                (0, 255, 0),
                2,
            )
        for i, (x1, x2) in enumerate(white_keys):
            cv2.line(
                output_image,
                (int(x1), int(keyboard_range[0] + scan_y)),
                (int(x2), int(keyboard_range[0] + scan_y)),
                (0, i * 128 % 255, 255),
                2,
            )

        # 結果を表示
        # cv2.imshow("Detected Keys", output_image)
        # cv2.waitKey(0)
        # cv2.destroyAllWindows()

        # 結果を表示
        cv2.imshow("Detected Keyboard", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        # 結果を保存
        # cv2.imwrite("detected_keyboard.jpg", output_image)

    # Calculate average width of the initially detected white keys
    widths = [(x2 - x1) for (x1, x2) in white_keys]
    avg_width = sum(widths) / len(widths) if widths else 0
    threshold_factor = 1.3  # Adjust as needed

    # Split wide keys automatically
    split_white_keys = []
    for x1, x2 in white_keys:
        width = x2 - x1
        if width > avg_width * threshold_factor:
            mid = x1 + width // 2
            split_white_keys.append((x1, mid))
            split_white_keys.append((mid, x2))
        else:
            split_white_keys.append((x1, x2))

    white_keys = split_white_keys

    sounds = ["C", "D", "E", "F", "G", "A", "B"]
    first_double = None
    second_doulbe = None
    for i in range(len(white_keys) - 1):
        if not first_double and white_keys[i][1] == white_keys[i + 1][0]:
            first_double = i
        elif first_double and white_keys[i][1] == white_keys[i + 1][0]:
            second_double = i
            break
    if second_double - first_double == 3:
        first_sound = 6 - first_double
    elif second_double - first_double == 4:
        first_sound = 2 - first_double

    return {
        "black_keys": black_keys,
        "white_keys": white_keys,
        "y": int(scan_y),
        "first_sound_index": first_sound,
        "first_sound_name": sounds[first_sound],
    }


if __name__ == "__main__":
    print(detect_keyboard(cv2.imread("./sample/test6.png"), debug=True))
    # detect_keyboard(cv2.imread("./sample/sample.jpg"), debug=True)
