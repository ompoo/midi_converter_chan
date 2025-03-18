import tkinter as tk
import tkinter.filedialog as fd

window = tk.Tk()
window.geometry("400x350")

def change_text():
    textLabel.configure(text="読み込み完了")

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

# btn_input = tk.Button(window, text="URL入力", command=input_url)
# btn_input.pack()

# textbox = tk.Text(window,bg="white",fg="red",height=1)
# textbox.pack()

textLabel = tk.Label(text="URL")
textLabel.pack()

entry = input_url(window)

btn = tk.Button(text="入力", command=change_text)
imageLabel = tk.Label()

btn.pack()
imageLabel.pack()



tk.mainloop()