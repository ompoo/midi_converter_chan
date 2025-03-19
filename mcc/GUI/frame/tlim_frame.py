from venv import create
import cv2
import tkinter as tk
from PIL import Image, ImageTk
from requests import get

from mcc.video_trimmer import get_duration, trim_video

from mcc.Video.VideoHolder import VideoHolder
from mcc.Video.keyboard_detector import create_midi, detect_keyboard


class TrimFrame(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent)
        self.controller = controller
        self.trim_coords = [0, 0, 0, 0]  # x1, y1, x2, y2
        self.dragging = False
        self.video_path = './tmp/video.mp4'
        
        # UI要素の作成
        self.textLabel = tk.Label(self, text="鍵盤位置を選んでください")
        self.textLabel.pack(pady=10)

        # 説明ラベル
        self.instructionLabel = tk.Label(
            self, text="マウスでドラッグして鍵盤領域を選択してください"
        )
        self.instructionLabel.pack(pady=5)

        # キャンバスの作成
        self.canvas = tk.Canvas(self, width=640, height=480)
        self.canvas.pack(pady=10)

        # マウスイベントの設定
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

        # 確定ボタン
        self.confirm_button = tk.Button(
            self, text="この範囲で確定", command=self.confirm_selection
        )
        self.confirm_button.pack(pady=10)
    
    def load_first_frame(self):
        """動画の最初のフレームを読み込んで表示する"""
        cap = cv2.VideoCapture(self.video_path)

        for i in range(30):
            ret, frame = cap.read()
            if not ret:
                break
            
        if ret:
            # BGRからRGBフォーマットへ変換
            img_conv = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            # Pillowイメージへ変換
            pil_img = Image.fromarray(img_conv)
            # リサイズ（必要に応じて）
            width, height = 640, 480
            pil_img = pil_img.resize((width, height), Image.LANCZOS)

            # TKイメージへ変換
            self.tk_img = ImageTk.PhotoImage(image=pil_img)
            self.canvas.create_image(0, 0, image=self.tk_img, anchor=tk.NW, tag="video")
            self.canvas.config(width=width, height=height)

            # 画像サイズを保存
            self.img_width = width
            self.img_height = height

        cap.release()

    def on_mouse_down(self, event):
        """マウス押下時の処理"""
        self.dragging = True
        self.trim_coords[0] = event.x
        self.trim_coords[1] = event.y

        # 既存の選択領域を削除
        self.canvas.delete("selection")

    def on_mouse_drag(self, event):
        """マウスドラッグ時の処理"""
        if self.dragging:
            self.trim_coords[2] = event.x
            self.trim_coords[3] = event.y

            # 既存の選択領域を削除して再描画
            self.canvas.delete("selection")
            self.canvas.create_rectangle(
                self.trim_coords[0],
                self.trim_coords[1],
                self.trim_coords[2],
                self.trim_coords[3],
                outline="red",
                width=2,
                tag="selection",
            )

    def on_mouse_up(self, event):
        """マウスリリース時の処理"""
        self.dragging = False
        self.trim_coords[2] = event.x
        self.trim_coords[3] = event.y

        # 座標を正規化（x1 < x2, y1 < y2になるように）
        self.normalize_coords()

        # 選択領域を強調表示
        self.canvas.delete("selection")
        self.canvas.create_rectangle(
            self.trim_coords[0],
            self.trim_coords[1],
            self.trim_coords[2],
            self.trim_coords[3],
            outline="red",
            width=2,
            tag="selection",
        )

        # 選択領域の情報表示
        selected_area = f"選択領域: ({self.trim_coords[0]}, {self.trim_coords[1]}) - ({self.trim_coords[2]}, {self.trim_coords[3]})"
        self.textLabel.config(text=selected_area)

    def normalize_coords(self):
        """座標を正規化する（x1 < x2, y1 < y2 になるように）"""
        x1, y1, x2, y2 = self.trim_coords
        self.trim_coords = [min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)]

    def confirm_selection(self):
        """選択領域を確定し、次の処理へ進む"""
        if all(coord > 0 for coord in self.trim_coords[2:]):
            # 座標を保存または処理
            print(f"トリミング領域が確定されました: {self.trim_coords}")

            vh = VideoHolder(self.video_path)
            for i in range(30):
                frame = vh.get_frame()
                if frame is None:
                    break

            y_coords = (
                int(max(0, self.trim_coords[1] * frame.shape[0] / self.img_height)),
                int(
                    min(
                        frame.shape[1],
                        self.trim_coords[3] * frame.shape[0] / self.img_height,
                    )
                ),
            )
            keyboard_keys = detect_keyboard(frame, y_coords)
            create_midi(vh, keyboard_keys)
            

            # コントローラーがあれば次の画面に遷移
            if self.controller:
                # トリミング座標をコントローラーに渡す
                self.controller.trim_coords = self.trim_coords
                # 次の画面に遷移
                self.controller.show_frame("octave")  # 次に表示するフレーム名
        else:
            # 選択されていない場合
            self.textLabel.config(text="領域を選択してください")

    def tkraise(self, aboveThis = None):
        # 最初のフレームを表示
        self.load_first_frame()
        return super().tkraise(aboveThis)
