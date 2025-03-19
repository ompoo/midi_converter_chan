import cv2

from mcc.Video import VideoHolder
from mcc.midi.midi_manager import MidiManager


def detect_keyboard(
    image: cv2.typing.MatLike, keyboard_range: tuple[int, int], debug: bool = False
) -> dict:
    if debug:
        # 検出結果を描画
        output_image = image.copy()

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
    min_black_key_width = (
        10 * image.shape[1] / 1920
    )  # ノイズ除去用（小さすぎる変化を無視）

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

    if black_keys[0][0] > 10 * image.shape[1] / 1920:
        white_keys.insert(0, (0, black_keys[0][0]))
    if black_keys[-1][1] < len(scan_line) - 10 * image.shape[1] / 1920:
        white_keys.append((black_keys[-1][1], len(scan_line) - 1))

    # Calculate average width of the initially detected white keys
    widths = [(x2 - x1) for (x1, x2) in white_keys]
    avg_width = sum(widths) / len(widths) if widths else 0
    print(avg_width)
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
    second_double = None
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
        cv2.imshow("Detected Keys", output_image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        # 結果を表示
        # cv2.imshow("Detected Keyboard", image)
        # cv2.waitKey(0)
        # cv2.destroyAllWindows()

        # 結果を保存
        cv2.imwrite("detected_keyboard.jpg", output_image)

    return {
        "black_keys": black_keys,
        "white_keys": white_keys,
        "y": int(keyboard_range[0] + scan_y),
        "first_sound_index": first_sound,
        "first_sound_name": sounds[first_sound],
    }


def create_midi(vh: VideoHolder, values: dict):
    mid = MidiManager()

    print(values)

    vh.restart()
    for i in range(30):
        frame = vh.get_frame()
        if frame is None:
            break

    start_numbers = {
        "C": 0,
        "C#": 1,
        "D": 2,
        "D#": 3,
        "E": 4,
        "F": 5,
        "F#": 6,
        "G": 7,
        "G#": 8,
        "A": 9,
        "A#": 10,
        "B": 11,
    }

    ranges = [-5, 0, 5]

    start_number = start_numbers[values["first_sound_name"]]
    if values["white_keys"][0][0] != 0:
        start_number -= 1

    key_status = []
    white_index = 0
    black_index = 0
    while white_index < len(values["white_keys"]) and black_index < len(
        values["black_keys"]
    ):
        if values["white_keys"][white_index][0] < values["black_keys"][black_index][0]:
            middle = int(
                values["white_keys"][white_index][0]
                + (
                    values["white_keys"][white_index][1]
                    - values["white_keys"][white_index][0]
                )
                / 2
            )
            key_status.append(
                {
                    "middle": middle,
                    "status": False,
                    "note_number": start_number,
                    "kind": "white",
                }
            )
            white_index += 1
        else:
            middle = int(
                values["black_keys"][black_index][0]
                + (
                    values["black_keys"][black_index][1]
                    - values["black_keys"][black_index][0]
                )
                / 2
            )
            key_status.append(
                {
                    "middle": middle,
                    "status": False,
                    "note_number": start_number,
                    "kind": "black",
                }
            )
            black_index += 1
        start_number += 1
    while white_index < len(values["white_keys"]):
        middle = int(
            values["white_keys"][white_index][0]
            + (
                values["white_keys"][white_index][1]
                - values["white_keys"][white_index][0]
            )
            / 2
        )
        key_status.append(
            {
                "middle": middle,
                "status": False,
                "note_number": start_number,
                "kind": "white",
            }
        )
        white_index += 1
        start_number += 1
    while black_index < len(values["black_keys"]):
        middle = int(
            values["black_keys"][black_index][0]
            + (
                values["black_keys"][black_index][1]
                - values["black_keys"][black_index][0]
            )
            / 2
        )
        key_status.append(
            {
                "middle": middle,
                "status": False,
                "note_number": start_number,
                "kind": "black",
            }
        )
        black_index += 1

    first_frame = vh.get_frame()
    first_frame_blurred = cv2.GaussianBlur(first_frame, (5, 5), 0)
    white_samples = []
    black_samples = []
    for dic in key_status:
        for i in range(len(ranges)):
            if dic["kind"] == "white":
                white_samples.append(first_frame_blurred[values["y"] + ranges[i], dic["middle"]])
                print(f'{first_frame_blurred[values["y"] + ranges[i], dic["middle"]]}, {dic["middle"]}, {dic["kind"]}')
            else:
                black_samples.append(first_frame_blurred[values["y"] + ranges[i], dic["middle"]])
                print(f'{first_frame_blurred[values["y"] + ranges[i], dic["middle"]]}, {dic["middle"]}, {dic["kind"]}')

    white_default = [sum(map(int, x)) / len(x) for x in zip(*white_samples)]
    black_default = [sum(map(int, x)) / len(x) for x in zip(*black_samples)]

    color_diff_threshold = 60
    frame_count = 0
    latest_event = 0

    with open("output.txt", "w") as f:
        while True:
            current_frame = vh.get_frame()
            if current_frame is None:
                break
            current_frame_blurred = cv2.GaussianBlur(current_frame, (5, 5), 0)
            for dic in key_status:
                diffs = []
                for i in range(len(ranges)):
                    color = current_frame_blurred[values["y"] + ranges[i], dic["middle"]]
                    if dic["kind"] == "white":
                        diffs.append(
                            sum(
                                [
                                    abs(color[j] - white_default[j])
                                    for j in range(len(color))
                                ]
                            )
                        )
                    else:
                        diffs.append(
                            sum(
                                [
                                    abs(color[j] - black_default[j])
                                    for j in range(len(color))
                                ]
                            )
                        )
                if sorted(diffs)[int(len(ranges) / 2)] > color_diff_threshold:
                    time = int((frame_count * 480 * 120) / (vh.cap.get(cv2.CAP_PROP_FPS) * 60)) - latest_event
                    if not dic["status"]:
                        mid.add_note_on(dic["note_number"], time)
                        f.write(f"on: {dic['note_number']} {time}\n")
                        latest_event += time
                        dic["status"] = True
                else:
                    if dic["status"]:
                        time = int((frame_count * 480 * 120) / (vh.cap.get(cv2.CAP_PROP_FPS) * 60)) - latest_event
                        mid.add_note_off(dic["note_number"], time)
                        f.write(f"off: {dic['note_number']} {time}\n")
                        latest_event += time
                        dic["status"] = False
            frame_count += 1
                
    mid.save("./output.mid")
