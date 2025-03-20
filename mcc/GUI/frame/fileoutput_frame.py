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
        file_path = fd.asksaveasfilename(initialfile="output.mid", filetypes=[("MIDI files", "*.mid"), ("All files", "*.*")])
        if file_path:
            print("保存先:", file_path)
            src_file = r'./tmp/output.mid'
            try:
                shutil.copy(src_file, file_path)
                print(f"'{src_file}' の内容を '{file_path}' に保存しました")
            except Exception as e:
                print("ファイルのコピー中にエラーが発生しました:", e)
        try:
            shutil.rmtree(r'./tmp')
        except Exception as e:
            print("一時フォルダの削除中にエラーが発生しました:", e)
        self.controller.show_frame("input")
