import tkinter as tk

class OctaveAdjustFrame(tk.Frame):
    def __init__(self, parent,controller=None):
        super().__init__(parent)
        self.controller = controller
    
        self.textLabel1 = tk.Label(self, text="オクターブを変更する")
        self.textLabel1.pack()

        self.textLabel2 = tk.Label(self,text="オクターブの値: ")
        self.textLabel2.pack()

        self.var = tk.IntVar(self)
        self.var.set(0)

        self.scale = tk.Scale(self, label="オクターブ", length=300, showvalue=0,resolution=1,sliderlength=20, from_=-6,to=6, variable=self.var, orient=tk.HORIZONTAL, command=self.octave_value) 
        self.scale.pack()

        self.playbtn = tk.Button(self, text="再生", command=self.check_octave)
        self.playbtn.pack(side=tk.LEFT)

        self.stopbtn = tk.Button(self, text="停止", command=self.stop_music)
        self.stopbtn.pack(side=tk.LEFT)

        self.btn2 = tk.Button(self, text="OK", command=self.go_last)
        self.btn2.pack(side=tk.LEFT)

    def octave_value(self,value):
        # print("オクターブの値:", value)
        self.textLabel2.configure(text="オクターブの値: " + value)

    def check_octave(self):
        value = self.var.get()
        print("音楽を再生中です")

    def stop_music(self):
        print("音楽を停止します")

    def go_last(self):
        self.controller.show_frame("output")
        # frame2.tkraise()

