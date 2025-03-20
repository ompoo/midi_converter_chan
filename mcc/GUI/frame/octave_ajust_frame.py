import tkinter as tk
from mcc.get_movie_title import get_youtube_thumbnail as gyt
from PIL import Image, ImageTk

from mcc.midi.midi_manager import MidiManager
from mcc.midi.midi_play import MidiPlayer

class OctaveAdjustFrame(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent)
        self.controller = controller

        # タイトルラベル（上部）－相対的に配置
        self.title_label = tk.Label(self, text="オクターブ調整")
        self.title_label.place(relx=0.5, rely=0.02, anchor='n', relwidth=0.9, relheight=0.1)

        self.thumbnail_label = tk.Label(self)
        self.thumbnail_label.place(rely=0.13, relheight=0.5)
    
        self.octave_value_label = tk.Label(self, text="オクターブの値: 0")
        self.octave_value_label.place(relx=0.05, rely=0.66, relwidth=0.9, relheight=0.05)

        # スケールウィジェット（横幅は全体の90%）
        self.var = tk.IntVar(self)
        self.var.set(0)
        self.scale = tk.Scale(self,
                              label="オクターブ",
                              showvalue=0,
                              resolution=1,
                              sliderlength=20,
                              from_=-6,
                              to=6,
                              variable=self.var,
                              orient=tk.HORIZONTAL,
                              command=self.octave_value)
        self.scale.place(relx=0.05, rely=0.72, relwidth=0.9, relheight=0.1)

        # ボタン類をまとめるフレーム（横幅90%、配置は下部）
        button_frame = tk.Frame(self)
        button_frame.place(relx=0.05, rely=0.84, relwidth=0.9, relheight=0.1)
        self.play_btn = tk.Button(button_frame, text="▶ 再生", command=self.check_octave)
        self.play_btn.place(relx=0.0, rely=0.1, relwidth=0.3, relheight=0.8)
        self.stop_btn = tk.Button(button_frame, text="■ 停止", command=self.stop_music)
        self.stop_btn.place(relx=0.35, rely=0.1, relwidth=0.3, relheight=0.8)
        self.ok_btn = tk.Button(button_frame, text="✓ 確定", command=self.go_last)
        self.ok_btn.place(relx=0.70, rely=0.1, relwidth=0.3, relheight=0.8)

        # リサイズ時にサムネイルを更新
        self.bind("<Configure>", self.on_resize)
    
    def on_resize(self, event):
        # ウィンドウサイズ変更時にサムネイルの再配置を行う
        self._update_image()

        

        # MIDIプレーヤーの初期化
        self.midiplay = MidiPlayer()
        self.midiplay.initialize()

    def octave_value(self, value):
        # 整数に変換
        try:
            octave = int(value)
            self.octave_value_label.configure(text=f"オクターブの値: {octave}")
            
            # MIDIプレーヤーのオクターブを変更
            self.midiplay.change_octave(octave)
        except ValueError:
            pass

    def check_octave(self):
        # 現在のオクターブ値を取得して再生
        value = self.var.get()
        self.midiplay.stop_playback()
        self.midiplay.change_octave(value)  # 念のため再設定
        self.midiplay.play_midi_file("./tmp/output.mid")
        print(f"音楽を再生中です (オクターブ: {value})")

    def stop_music(self):
        # 再生を停止
        self.midiplay.stop_playback()
        print("音楽を停止します")

    def go_last(self):
        # 停止してから次の画面へ
        self.midiplay.stop_playback()
        self.controller.show_frame("output")
    
    def update_thumbnail(self):
        url = self.controller.data.get("url")
        if url:
            gyt(url)
            path = "./tmp/thumbnail.jpg"
            try:
                img = Image.open(path)
            except Exception as e:
                self.thumbnail_label.config(text="サムネイルを取得できません")
                return
            # オリジナル画像を保存（アスペクト比維持用）
            self.original_image = img.copy()
            self._update_image()
        else:
            self.thumbnail_label.config(text="サムネイルを取得できません")
    

    # オーバーライド
    def tkraise(self, above_this=None):
        # フレームを表示する際に初期化
        result = super().tkraise(above_this)
        self.update_thumbnail()
        
        # MIDIプレーヤーが初期化されていない場合は初期化
        if self.midiplay.midiout is None:
            self.midiplay.initialize()
            
        # コントローラーから以前の設定を読み込む
        if self.controller and "octave" in self.controller.data:
            saved_octave = self.controller.data["octave"]
            self.var.set(saved_octave)
            self.octave_value_label.configure(text=f"オクターブの値: {saved_octave}")
            self.midiplay.change_octave(saved_octave)
            
        return result
    
    def __del__(self):
        # クラスが破棄されるとき、MIDIリソースを解放
        if hasattr(self, 'midiplay'):
            self.midiplay.close()

    def cleanup(self):
        """フレームが非表示になる前に呼び出され、MIDIリソースを解放します"""
        print("OctaveAdjustFrame のクリーンアップを実行します")
        if hasattr(self, 'midiplay'):
            # 再生停止と資源解放
            self.midiplay.stop_playback()
            self.midiplay.close()
            # フレームが再表示されたときに初期化されるように
            self.midiplay = None
    def _update_image(self):
        if not hasattr(self, "original_image"):
            return
        # サムネイルラベルの現在の高さ（ピクセル）を取得
        label_height = self.thumbnail_label.winfo_height()
        if label_height < 2:
            # まだサイズが確定していない場合、親ウィジェットの高さから相対値を計算
            label_height = int(self.winfo_height() * 0.5)
        orig_w, orig_h = self.original_image.size
        # アスペクト比を維持して、新しい横幅を計算
        new_width = int(label_height * (orig_w / orig_h))
        # 画像の縦サイズは label_height に合わせ、横は計算結果に合わせる
        resized = self.original_image.resize((new_width, label_height), Image.LANCZOS)
        photo = ImageTk.PhotoImage(resized)
        self.thumbnail_label.config(image=photo, text="")
        self.thumbnail_label.image = photo  # GC防止のため保持

        # 親ウィジェットの横幅を取得してサムネイルを中央配置する
        parent_width = self.winfo_width()
        x = (parent_width - new_width) // 2
        # place_configureでx座標と幅を更新
        self.thumbnail_label.place_configure(x=x)

