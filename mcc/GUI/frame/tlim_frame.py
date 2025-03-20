import threading
from venv import create
import cv2
import tkinter as tk
from tkinter import ttk, messagebox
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
        self.current_frame = 0
        self.total_frames = 0
        self.cap = None
        
        # 開始・終了フレーム
        self.start_frame = 0
        self.end_frame = 0
        
        # UI要素の作成
        self.textLabel = tk.Label(self, text="鍵盤位置を選んでください")
        self.textLabel.pack(pady=10)
        
        # 説明ラベル
        self.instructionLabel = tk.Label(self, text="マウスでドラッグして鍵盤領域を選択してください")
        self.instructionLabel.pack(pady=5)
        
        # キャンバスの作成
        self.canvas = tk.Canvas(self, width=720, height=405)
        self.canvas.pack(pady=10)
        
        # フレーム選択用スライダー
        self.slider_frame = tk.Frame(self)
        self.slider_frame.pack(fill=tk.X,padx=(10,130), pady=5)
        
        self.frame_label = tk.Label(self.slider_frame, text="フレーム:")
        self.frame_label.pack(side=tk.LEFT, padx=5)
        

        self.frame_entry = tk.Entry(self.slider_frame, width=5)
        self.frame_entry.pack(side=tk.LEFT, padx=5)
        self.frame_entry.bind("<Return>", self.on_frame_entry)
        
        self.frame_count_label = tk.Label(self.slider_frame, text="/0")
        self.frame_count_label.pack(side=tk.LEFT, padx=5)
        
        # 開始・終了フレーム設定用フレーム
        self.trim_frame = tk.Frame(self)
        self.trim_frame.pack(fill=tk.X, pady=5)
        
        # 開始フレーム設定ボタンとラベル
        self.set_start_btn = tk.Button(self.trim_frame, text="開始位置を設定", command=self.set_start_frame)
        self.set_start_btn.pack(side=tk.LEFT, padx=5)
        
        self.start_frame_label = tk.Label(self.trim_frame, text="開始: 0")
        self.start_frame_label.pack(side=tk.LEFT, padx=5)
        
        # 終了フレーム設定ボタンとラベル
        self.set_end_btn = tk.Button(self.trim_frame, text="終了位置を設定", command=self.set_end_frame)
        self.set_end_btn.pack(side=tk.LEFT, padx=5)
        
        self.end_frame_label = tk.Label(self.trim_frame, text="終了: 0")
        self.end_frame_label.pack(side=tk.LEFT, padx=5)
        
        # 範囲プレビューボタン
        self.preview_range_btn = tk.Button(self.trim_frame, text="範囲プレビュー", command=self.preview_range)
        self.preview_range_btn.pack(side=tk.LEFT, padx=5)
        
        # マウスイベントの設定
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        
        # 確定ボタン
        self.confirm_button = tk.Button(self, text="この範囲で確定", command=self.confirm_selection)
        self.confirm_button.pack(pady=10)

        self.frame_slider = ttk.Scale(
            self.slider_frame, 
            from_=0, 
            to=100,  # 仮の値（動画読み込み時に更新）
            orient=tk.HORIZONTAL, 
            command=self.on_slider_change
        )
        self.frame_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # スライダーのリリースイベントを追加
        self.frame_slider.bind("<ButtonRelease-1>", self.on_slider_release)
        
    def initialize_video(self):
        """動画を初期化し、総フレーム数を取得する"""
        if self.cap is not None:
            self.cap.release()
            
        self.cap = cv2.VideoCapture(self.video_path)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # スライダーの範囲を更新
        self.frame_slider.config(to=self.total_frames-1)
        self.frame_count_label.config(text=f"/{self.total_frames-1}")
        
        # 開始・終了フレームを初期化
        self.start_frame = 0
        self.end_frame = self.total_frames - 1
        self.start_frame_label.config(text=f"開始: {self.start_frame}")
        self.end_frame_label.config(text=f"終了: {self.end_frame}")
        
        # 最初のフレームを表示
        self.load_frame(0)
    
    def set_start_frame(self):
        """現在のフレームを開始フレームとして設定"""
        self.start_frame = self.current_frame
        self.start_frame_label.config(text=f"開始: {self.start_frame}")
        
        # 開始フレームが終了フレームより後になった場合、終了フレームも更新
        if self.start_frame > self.end_frame:
            self.end_frame = self.start_frame
            self.end_frame_label.config(text=f"終了: {self.end_frame}")
    
    def set_end_frame(self):
        """現在のフレームを終了フレームとして設定"""
        self.end_frame = self.current_frame
        self.end_frame_label.config(text=f"終了: {self.end_frame}")
        
        # 終了フレームが開始フレームより前になった場合、開始フレームも更新
        if self.end_frame < self.start_frame:
            self.start_frame = self.end_frame
            self.start_frame_label.config(text=f"開始: {self.start_frame}")
    
    def preview_range(self):
        """設定した範囲をプレビュー表示（簡単な確認用）"""
        # 開始フレームに移動
        self.frame_slider.set(self.start_frame)
        self.load_frame(self.start_frame)
        
        # メッセージ表示
        duration_sec = (self.end_frame - self.start_frame) / self.cap.get(cv2.CAP_PROP_FPS)
        self.textLabel.config(text=f"選択範囲: {self.start_frame}〜{self.end_frame} (約{duration_sec:.1f}秒)")
    
    def load_frame(self, frame_number):
        """指定したフレーム番号のフレームを表示する (高速化版)"""
        if self.cap is None:
            return
            
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = self.cap.read()
        
        if ret:
            # 必要に応じてリサイズ (OpenCVのresize関数を使用)
            width, height = 720, 405
            frame = cv2.resize(frame, (width, height))
            
            # BGRからRGBに変換
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # NumPy配列を直接使ってPhotoImageを作成
            self.tk_img = ImageTk.PhotoImage(image=Image.fromarray(frame))
            
            self.canvas.delete('video')
            self.canvas.create_image(0, 0, image=self.tk_img, anchor=tk.NW, tag='video')
            self.canvas.config(width=width, height=height)
            
            # 画像サイズを保存
            self.img_width = width
            self.img_height = height
            
            # 選択範囲を再描画
            if all(coord > 0 for coord in self.trim_coords[2:]):
                self.redraw_selection()

    def on_slider_change(self, value):
        """スライダーの値が変更されたときの処理"""
        frame_number = int(float(value))
        self.current_frame = frame_number
        self.frame_entry.delete(0, tk.END)
        self.frame_entry.insert(0, str(frame_number))
        self.load_frame(frame_number)
    
    def on_frame_entry(self, event):
        """フレーム番号を入力して直接ジャンプする処理"""
        try:
            frame_number = int(self.frame_entry.get())
            if 0 <= frame_number < self.total_frames:
                self.current_frame = frame_number
                self.frame_slider.set(frame_number)
                self.load_frame(frame_number)
        except ValueError:
            pass
    
    def redraw_selection(self):
        """選択領域を再描画する"""
        self.canvas.delete('selection')
        self.canvas.create_rectangle(
            self.trim_coords[0], self.trim_coords[1],
            self.trim_coords[2], self.trim_coords[3],
            outline='red', width=2, tag='selection'
        )
    
    # 以下の既存のメソッドはそのまま使用
    def on_mouse_down(self, event):
        """マウス押下時の処理"""
        self.dragging = True
        self.trim_coords[0] = event.x
        self.trim_coords[1] = event.y
        
        # 既存の選択領域を削除
        self.canvas.delete('selection')
    
    def on_mouse_drag(self, event):
        """マウスドラッグ時の処理"""
        if self.dragging:
            self.trim_coords[2] = event.x
            self.trim_coords[3] = event.y
            
            # 既存の選択領域を削除して再描画
            self.canvas.delete('selection')
            self.canvas.create_rectangle(
                self.trim_coords[0], self.trim_coords[1],
                self.trim_coords[2], self.trim_coords[3],
                outline='red', width=2, tag='selection'
            )
      
    def on_mouse_up(self, event):
        """マウスリリース時の処理"""
        self.dragging = False
        self.trim_coords[2] = event.x
        self.trim_coords[3] = event.y
        
        # 座標を正規化（x1 < x2, y1 < y2になるように）
        self.normalize_coords()
        
        # 選択領域を強調表示
        self.canvas.delete('selection')
        self.canvas.create_rectangle(
            self.trim_coords[0], self.trim_coords[1],
            self.trim_coords[2], self.trim_coords[3],
            outline='red', width=2, tag='selection'
        )
        
        # 選択領域の情報表示
        selected_area = f"選択領域: ({self.trim_coords[0]}, {self.trim_coords[1]}) - ({self.trim_coords[2]}, {self.trim_coords[3]})"
        self.textLabel.config(text=selected_area)
    
    def on_slider_change(self, value):
        """スライダーの値が変更されたときの処理（フレーム番号のみ更新）"""
        frame_number = int(float(value))
        self.current_frame = frame_number
        self.frame_entry.delete(0, tk.END)
        self.frame_entry.insert(0, str(frame_number))
        # フレームの読み込みはここでは行わない

    def on_slider_release(self, event):
        """スライダーから手を離した時の処理（実際にフレームを読み込む）"""
        self.load_frame(self.current_frame)

    def normalize_coords(self):
        """座標を正規化する（x1 < x2, y1 < y2 になるように）"""
        x1, y1, x2, y2 = self.trim_coords
        self.trim_coords = [
            min(x1, x2), min(y1, y2),
            max(x1, x2), max(y1, y2)
        ]

    def confirm_selection(self):
        """選択領域と開始・終了フレームを確定し、次の処理へ進む"""
        if all(coord > 0 for coord in self.trim_coords[2:]):

            # ポップアップ表示
            self.processing_popup()

            # 座標を保存または処理
            print(f"トリミング領域が確定されました: {self.trim_coords}")
            print(f"開始フレーム: {self.start_frame}, 終了フレーム: {self.end_frame}")
            self.start_frame += 1
            self.end_frame += 1

            vh = VideoHolder(self.video_path)
            for i in range(self.start_frame):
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

            threading.Thread(target=self._process_video, args=(frame, y_coords, vh)).start()
        else:
            # 選択されていない場合
            self.textLabel.config(text="領域を選択してください")

    def processing_popup(self):
        """処理中ポップアップの表示"""
        self.popup = tk.Toplevel(self)
        self.popup.title("処理中")
        self.popup.geometry("200x100")
        self.popup.transient(self)  # メインウィンドウの前面に
        self.popup.grab_set()  # 背後の操作を無効化

        label = ttk.Label(self.popup, text="処理中...", font=("Arial", 14))
        label.pack(expand=True, pady=20)

        self.popup.update_idletasks()  # 画面を即座に更新

    def process_complete(self):
        """処理完了時にポップアップを閉じて次の画面に遷移"""
        self.popup.destroy()  # ポップアップを閉じる
        if self.controller:
            # 次の画面に遷移
            self.controller.show_frame("octave")

    def _process_video(self, first_frame: cv2.typing.MatLike, y_coords: tuple, vh: VideoHolder):
        keyboard_keys = detect_keyboard(first_frame, y_coords)
        create_midi(vh, keyboard_keys, self.start_frame, self.end_frame)
        vh.close()
        self.cap.release()
        self.after(0, self.process_complete)

    def tkraise(self, aboveThis = None):
        # 動画を初期化して最初のフレームを表示
        self.initialize_video()
        return super().tkraise(aboveThis)
        
    def __del__(self):
        """オブジェクト破棄時に動画キャプチャをリリース"""
        if self.cap is not None:
            self.cap.release()