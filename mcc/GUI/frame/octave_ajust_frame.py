import tkinter as tk
from mcc.get_movie_title import get_youtube_thumbnail as gyt
from PIL import Image, ImageTk

from mcc.midi.midi_manager import MidiManager
from mcc.midi.midi_play import MidiPlayer

class OctaveAdjustFrame(tk.Frame):
    def __init__(self, parent,controller=None):
        super().__init__(parent)
        self.controller = controller
    
        self.title_label = tk.Label(self, text="オクターブ調整")
        self.title_label.pack(pady=(0, 15))

        self.thumbnail_label = tk.Label(self)
        self.thumbnail_label.pack(pady=10)
    
        self.octave_value_label = tk.Label(self,text="オクターブの値: ")
        self.octave_value_label.pack(pady=(15, 5))

        self.var = tk.IntVar(self)
        self.var.set(0)
        self.scale = tk.Scale(self, label="オクターブ", length=300, showvalue=0,resolution=1,sliderlength=20, from_=-6,to=6, variable=self.var, orient=tk.HORIZONTAL, command=self.octave_value) 
        self.scale.pack()

        self.play_btn = tk.Button(self, text="▶ 再生", command=self.check_octave)
        self.play_btn.pack(side="left", padx=5)

        self.stop_btn = tk.Button(self, text="■ 停止", command=self.stop_music)
        self.stop_btn.pack(side="left", padx=5)

        self.ok_btn = tk.Button(self, text="✓ 確定", command=self.go_last)
        self.ok_btn.pack(side="left", padx=5)

        self.midiplay = MidiPlayer()

    def octave_value(self,value):
        # print("オクターブの値:", value)
        self.octave_value_label.configure(text="オクターブの値: " + value)
        self.midiplay.change_octave(value)

    def check_octave(self):
        value = self.var.get()
        self.midiplay.initialize()
        self.midiplay.play_midi_file("./sample/midi_sample.mid")
        print("音楽を再生中です")

    def stop_music(self):
        print("音楽を停止します")

    def go_last(self):
        self.controller.show_frame("output")
        # frame2.tkraise()
    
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
    
    def tkraise(self, above_this=None):
        super().tkraise(above_this)
        self.update_thumbnail()
    

