import cv2
import numpy as np
import matplotlib.pyplot as plt

# 画像を読み込む
image_path = "./sample/sample.jpg"
image = cv2.imread(image_path)

# グレースケール化
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# エッジ検出（Cannyフィルタ）
edges = cv2.Canny(gray, 50, 150)

# Hough変換で水平方向の線を検出
lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=100, maxLineGap=10)

# 水平線のy座標を収集
y_coords = []
if lines is not None:
    for line in lines:
        x1, y1, x2, y2 = line[0]
        if abs(y1 - y2) < 5:  # 水平ラインのみ抽出
            y_coords.append((y1 + y2) / 2)

y_coords.sort()
y_ranges = {(y_coords[i], y_coords[i + 1]): 0 for i in range(len(y_coords) - 1)}

# 垂直線のx座標を収集
x_coords = []
if lines is not None:
    for line in lines:
        x1, y1, x2, y2 = line[0]
        if abs(x1 - x2) < 5:  # 垂直ラインのみ抽出
            x_coords.append((y1, y2))

for x1, x2 in x_coords:
    for y_range in y_ranges.keys():
        if x1 < y_range[1] and y_range[0] < x2:
            y_ranges[y_range] += 1

# y座標をクラスタリングして、最も多いラインを鍵盤とみなす
if len(y_ranges) > 0:
    # 最も多いラインを取得
    keyboard_range = max(y_ranges, key=y_ranges.get)
    # 鍵盤部分を切り抜く
    keyboard_region = image[int(keyboard_range[0]):int(keyboard_range[1]), :]
else:
    keyboard_region = image  # 失敗時は全体を返す

# 結果を表示
cv2.imshow("Detected Keyboard", keyboard_region)
cv2.waitKey(0)
cv2.destroyAllWindows()

# 結果を保存
cv2.imwrite("detected_keyboard.jpg", keyboard_region)
