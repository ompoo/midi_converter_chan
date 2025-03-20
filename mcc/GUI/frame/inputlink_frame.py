import tkinter as tk
from tkinter import messagebox
from mcc.youtube_dler import youtube_dler as ydl
from PIL import Image, ImageTk

class InputLinkFrame(tk.Frame):
    def __init__(self, parent,controller=None):
        super().__init__(parent)
        self.controller = controller


        
        # Pillowを使って画像を開き、tk.PhotoImageに変換
         # UIコンポーネント
        self.titleLabel = tk.Label(self, text="Midi Converter Chan", font=("Arial", 24))
        self.titleLabel.pack(pady=(20, 20), padx=20,fill=tk.X)
        
        self.entry = self.create_url_entry()
        self.entry.pack(padx=10, pady=10)
        
        self.btn = tk.Button(self, text="入力", command=self.process_url)
        self.btn.pack()
        self.image = Image.open("./sample/MCCchan.jpg")  # 画像を開く
         # 画像の元のサイズを取得
        original_width, original_height = self.image.size

        # 縦横比を維持してリサイズするための新しいサイズを計算
        max_width = 720 * 1.5
        max_height = 405 * 1.5

        # 縦横比を維持したサイズ変更
        ratio = min(max_width / original_width, max_height / original_height)
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)

        # 画像をリサイズ
        self.image = self.image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        self.photo = ImageTk.PhotoImage(self.image)  # tkinterが扱える形式に変換

        # ラベルに画像を設定
        self.image_label = tk.Label(self, image=self.photo)
        self.image_label.pack()
       
    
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
        self.titleLabel.configure(text="読み込み中...",font=("Arial", 24),  )
        self.titleLabel.update_idletasks()
        
        try:
            self.controller.data["url"] = user_input
            ydl(user_input, r'./tmp')
            #もし10秒変化がなかったなエラー処理
            #ファイル名がhttpから始まらない場合エラー処理
            self.controller.show_frame("trim")
        except Exception as e:
            messagebox.showerror("エラー",text=f"エラー: {str(e)}")
