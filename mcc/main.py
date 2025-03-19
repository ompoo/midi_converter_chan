import tkinter as tk
import tkinter.filedialog as fd
from youtube_dler import youtube_dler as ydl
import shutil

window = tk.Tk()
window.geometry("400x350")
window.grid_rowconfigure(0, weight=1)
window.grid_columnconfigure(0, weight=1)

main_frame = tk.Frame(window)
main_frame.grid(row=0, column=0, sticky="nsew")

def input_url(parent):
    entry = tk.Entry(parent)
    placeholder = "リンク名を入力してください"
    entry.insert(0, placeholder)
    entry.config(fg='grey')  # プレースホルダー用の文字色を設定
    entry.pack()
    # user_input = entry.get()
    # print("ユーザーの入力:", user_input)

    def on_focus_in(event):
        if entry.get() == placeholder:
            entry.delete(0, tk.END)
            entry.config(fg='black') 
        
    def on_focus_out(event):
        if entry.get() == "":
            entry.insert(0, placeholder)
            entry.config(fg='grey')

    entry.bind("<FocusIn>", on_focus_in) #入力するときは元書いてあった文字を消したい
    entry.bind("<FocusOut>", on_focus_out) #入力が何もされなかったら元の文字を表示

    return entry

textLabel = tk.Label(main_frame, text="URL")
textLabel.pack()

entry = input_url(main_frame)
entry.pack()



frame1 = tk.Frame(window)
frame1.grid(row=0, column=0, sticky="nsew")

textLabel1 = tk.Label(frame1, text="オクターブを変更する")
textLabel1.pack()

textLabel2 = tk.Label(frame1, text="オクターブの値: ")
textLabel2.pack()

var = tk.IntVar(frame1)
var.set(0) 

def octave_value(value):
    # print("オクターブの値:", value)
    textLabel2.configure(text="オクターブの値: " + value)

scale = tk.Scale(frame1, label="オクターブ", length=300, showvalue=0,resolution=1,sliderlength=20, from_=-6,to=6, variable=var, orient=tk.HORIZONTAL, command=octave_value) 
scale.pack()

def check_octave():
    value = var.get()
    print("音楽を再生中です")
playbtn = tk.Button(frame1, text="再生", command=check_octave)
playbtn.pack(side=tk.LEFT)

def stop_music():
    print("音楽を停止します")
stopbtn = tk.Button(frame1, text="停止", command=stop_music)
stopbtn.pack(side=tk.LEFT)


frame2 = tk.Frame(window)
frame2.grid(row=0, column=0, sticky="nsew")

textLabel3 = tk.Label(frame2, text="完了")
textLabel3.pack()


def go_last():
    frame2.tkraise()

btn2 = tk.Button(frame1, text="OK", command= go_last)
btn2.pack(side=tk.LEFT)


def file_save():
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


button = tk.Button(frame2, text='ファイルを保存する', command=file_save)
button.pack()


def change_text():
    user_input = entry.get()
    textLabel.configure(text="読み込み中")
    textLabel.update_idletasks()
    ydl(user_input, r'.\\tmp')
    #textLabel.configure(text="完了")
    frame1.tkraise()
btn = tk.Button(main_frame,text="入力", command=change_text)
btn.pack()

main_frame.tkraise()
tk.mainloop()