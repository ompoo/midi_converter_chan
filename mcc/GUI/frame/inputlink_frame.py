import tkinter as tk
from tkinter import messagebox
from mcc.youtube_dler import youtube_dler as ydl

class InputLinkFrame(tk.Frame):
    def __init__(self, parent,controller=None):
        super().__init__(parent)
        self.controller = controller
        
        # UIコンポーネント
        self.titleLabel = tk.Label(self, text="Midi Converter Chan", font=("Arial", 24))
        self.titleLabel.pack(pady=(20, 20), padx=20)
        
        self.entry = self.create_url_entry()
        self.entry.pack(padx=10, pady=10)
        
        self.btn = tk.Button(self, text="入力", command=self.process_url)
        self.btn.pack()
    
    def create_url_entry(self):
        entry = tk.Entry(self, justify="center", width=40)
        self.placeholder = "ここにYoutubeのリンクを貼り付けてください"
        entry.insert(0, self.placeholder)
        entry.config(fg='grey')
        
        def on_focus_in(event):
            if entry.get() == self.placeholder:
                entry.delete(0, tk.END)
                entry.config(fg='black') 
            
        def on_focus_out(event):
            if entry.get() == "":
                entry.insert(0, self.placeholder)
                entry.config(fg='grey')
        
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        return entry
    
    def process_url(self):
        user_input = self.entry.get()
        if user_input == self.placeholder or not user_input.strip():
            messagebox.showerror("入力エラー", "正しいURLを入力してください")
            return
        self.titleLabel.configure(text="読み込み中...")
        self.titleLabel.update_idletasks()
        
        try:
            self.controller.data["url"] = user_input
            ydl(user_input, r'./tmp')
            #もし10秒変化がなかったなエラー処理
            #ファイル名がhttpから始まらない場合エラー処理
            self.controller.show_frame("trim")
        except Exception as e:
            messagebox.showerror("エラー",text=f"エラー: {str(e)}")
