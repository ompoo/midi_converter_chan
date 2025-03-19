import tkinter as tk
import tkinter.filedialog as fd
import shutil
class FileOutputFrame(tk.Frame):
    def __init__(self, parent,controller=None):
        super().__init__(parent)
        self.controller = controller
        # UIコンポーネント
        self.textLabel = tk.Label(self, text="完了")
        self.textLabel.pack()

        self.button = tk.Button(self, text='ファイルを保存する', command=self.file_save)
        self.button.pack()

    def file_save(self):
        src_file = fd.askopenfilename(title="コピーするファイルを選択",filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")])
        if not src_file:
            print("コピー元ファイルが選択されませんでした")
            return
        file_path = fd.asksaveasfilename(initialfile="midifile.mp4", filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")])
        if file_path:
            print("保存先:", file_path)
            #src_file = r'.\\tmp'
            try:
                shutil.copy(src_file, file_path)
                print(f"'{src_file}' の内容を '{file_path}' に保存しました")
            except Exception as e:
                print("ファイルのコピー中にエラーが発生しました:", e)
