import tkinter as tk
from mcc.get_movie_title import get_youtube_thumbnail as gyt
from PIL import Image, ImageTk

from mcc.midi.midi_manager import MidiManager
from mcc.midi.midi_play import MidiPlayer

class OctaveAdjustFrame(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent)
        self.controller = controller
    
        self.title_label = tk.Label(self, text="オクターブ調整")
        self.title_label.pack(pady=(0, 15))

        self.thumbnail_label = tk.Label(self)
        self.thumbnail_label.pack(pady=10)
    
        self.octave_value_label = tk.Label(self, text="オクターブの値: 0")
        self.octave_value_label.pack(pady=(15, 5))

        self.var = tk.IntVar(self)
        self.var.set(0)
        self.scale = tk.Scale(self, label="オクターブ", length=300, showvalue=0,
                             resolution=1, sliderlength=20, from_=-6, to=6, 
                             variable=self.var, orient=tk.HORIZONTAL, 
                             command=self.octave_value) 
        self.scale.pack()

        self.play_btn = tk.Button(self, text="▶ 再生", command=self.check_octave)
        self.play_btn.pack(side="left", padx=5)

        self.stop_btn = tk.Button(self, text="■ 停止", command=self.stop_music)
        self.stop_btn.pack(side="left", padx=5)

        self.ok_btn = tk.Button(self, text="✓ 確定", command=self.go_last)
        self.ok_btn.pack(side="left", padx=5)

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
            img = Image.open(path)
            img = img.resize((320, 180), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.thumbnail_label.configure(image=photo)
            self.thumbnail_label.image = photo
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