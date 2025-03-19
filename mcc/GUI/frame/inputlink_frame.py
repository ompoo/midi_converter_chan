""" import tkinter as tk
# from ..root import window 

# def input_url(main_frame):
#     entry = tk.Entry(main_frame)
#     placeholder = "リンク名を入力してください"
#     entry.insert(0, placeholder)
#     entry.config(fg='grey')  # プレースホルダー用の文字色を設定
#     entry.pack()
#     # user_input = entry.get()
#     # print("ユーザーの入力:", user_input)

#     def on_focus_in(event):
#         if entry.get() == placeholder:
#             entry.delete(0, tk.END)
#             entry.config(fg='black') 
        
#     def on_focus_out(event):
#         if entry.get() == "":
#             entry.insert(0, placeholder)
#             entry.config(fg='grey')

#     entry.bind("<FocusIn>", on_focus_in) #入力するときは元書いてあった文字を消したい
#     entry.bind("<FocusOut>", on_focus_out) #入力が何もされなかったら元の文字を表示

#     return entry



# def change_text():
#     user_input = entry.get()
#     textLabel.configure(text="読み込み中")
#     textLabel.update_idletasks()
#     ydl(user_input, r'.\\tmp')
#     #textLabel.configure(text="完了")
#     octave_ajust_frame.tkraise()


# main_frame = tk.Frame(window)
# main_frame.grid(row=0, column=0, sticky="nsew")


# textLabel = tk.Label(main_frame, text="URL")
# textLabel.pack()

# entry = input_url(main_frame)
# entry.pack()

# #btn = tk.Button(main_frame,text="入力", command=change_text)
# btn = tk.Button(main_frame,text="入力")
# btn.pack()
# """"""
"""

import tkinter as tk
from mcc.youtube_dler import youtube_dler as ydl

class InputLinkFrame(tk.Frame):
    def __init__(self, parent,controller=None):
        super().__init__(parent)
        self.controller = controller
        
        # UIコンポーネント
        self.textLabel = tk.Label(self, text="URL")
        self.textLabel.pack()
        
        self.entry = self.create_url_entry()
        self.entry.pack()
        
        self.btn = tk.Button(self, text="入力", command=self.process_url)
        self.btn.pack()
    
    def create_url_entry(self):
        entry = tk.Entry(self)
        placeholder = "リンク名を入力してください"
        entry.insert(0, placeholder)
        entry.config(fg='grey')
        
        def on_focus_in(event):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)
                entry.config(fg='black') 
            
        def on_focus_out(event):
            if entry.get() == "":
                entry.insert(0, placeholder)
                entry.config(fg='grey')
        
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        return entry
    
    def process_url(self):
        user_input = self.entry.get()
        self.textLabel.configure(text="読み込み中")
        self.textLabel.update_idletasks()
        
        try:
            self.controller.data["url"] = user_input
            ydl(user_input, r'.\\mcc\\tmp')
            self.controller.show_frame("octave")
        except Exception as e:
            self.textLabel.configure(text=f"エラー: {str(e)}")
