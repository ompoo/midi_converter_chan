# import tkinter as tk
# import tkinter.filedialog as fd
# from mcc.youtube_dler import youtube_dler as ydl
# import shutil

# window = tk.Tk()
# window.geometry("400x350")
# window.grid_rowconfigure(0, weight=1)
# window.grid_columnconfigure(0, weight=1)


# tk.mainloop()

import tkinter as tk
import tkinter.filedialog as fd
from mcc.youtube_dler import youtube_dler as ydl
import shutil

# フレームモジュールのインポート
from mcc.GUI.frame.inputlink_frame import InputLinkFrame
from mcc.GUI.frame.octave_ajust_frame import OctaveAdjustFrame
from mcc.GUI.frame.fileoutput_frame import FileOutputFrame
from mcc.GUI.frame.tlim_frame import TrimFrame


class Application:
    def __init__(self, master):
        self.master = master
        master.geometry("1000x1000")
        master.grid_rowconfigure(0, weight=1)
        master.grid_columnconfigure(0, weight=1)

        self.data = {"url": None, "octave": 0, "trim_coords": [0, 0, 0, 0]}
        
        
        # 各フレームの作成
        self.input_frame = InputLinkFrame(master, self)
        self.octave_frame = OctaveAdjustFrame(master, self)
        self.output_frame = FileOutputFrame(master, self)
        self.trim_frame = TrimFrame(master, self)

        # すべてのフレームを配置
        self.input_frame.grid(row=0, column=0, sticky="nsew")
        self.octave_frame.grid(row=0, column=0, sticky="nsew")
        self.output_frame.grid(row=0, column=0, sticky="nsew")
        self.trim_frame.grid(row=0, column=0, sticky="nsew")

        
        # 最初のフレームを表示
        self.show_frame("input")
    
    def show_frame(self, frame_name):
        if frame_name == "input":
            self.input_frame.tkraise()
        elif frame_name == "octave":
            self.octave_frame.tkraise()
        elif frame_name == "output":
            self.output_frame.tkraise()
        elif frame_name == "trim":
            self.trim_frame.tkraise()
        

if __name__ == "__main__":
    root = tk.Tk()
    app = Application(root)
    root.title("MIDI Converter Chan")
    tk.mainloop()